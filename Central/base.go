package main

import (
	"context"
	"embed"
	"errors"
	"fmt"
	"sort"
	"strconv"
	"time"

	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
)

//go:embed sql/*.sql
var schemas embed.FS

type Base struct{ *pgxpool.Pool }

// ouvreBase attend que PostgreSQL reponde (il demarre souvent en meme temps que nous), puis met les tables a jour.
func ouvreBase(ctx context.Context, url string) (*Base, error) {
	c, err := pgxpool.ParseConfig(url)
	if err != nil {
		return nil, errors.New("l'adresse de la base est mal ecrite") // l'erreur d'origine montrerait le mot de passe
	}
	p, err := pgxpool.NewWithConfig(ctx, c)
	if err != nil {
		return nil, err
	}
	for i := 0; ; i++ {
		if err = p.Ping(ctx); err == nil {
			break
		}
		if i >= 30 {
			p.Close()
			return nil, fmt.Errorf("la base ne repond pas : %w", err)
		}
		time.Sleep(time.Second)
	}
	b := &Base{p}
	if err := b.migre(ctx); err != nil {
		p.Close()
		return nil, err
	}
	return b, nil
}

func (b *Base) migre(ctx context.Context) error {
	return pgx.BeginFunc(ctx, b, func(t pgx.Tx) error {
		// Un seul service a la fois touche aux tables
		if _, err := t.Exec(ctx, "select pg_advisory_xact_lock(77390)"); err != nil {
			return err
		}
		if _, err := t.Exec(ctx, "create table if not exists migrations (nom text primary key, quand timestamptz not null default now())"); err != nil {
			return err
		}
		l, err := schemas.ReadDir("sql")
		if err != nil {
			return err
		}
		sort.Slice(l, func(i, j int) bool { return l[i].Name() < l[j].Name() })
		for _, f := range l {
			var fait bool
			if err := t.QueryRow(ctx, "select exists(select 1 from migrations where nom = $1)", f.Name()).Scan(&fait); err != nil {
				return err
			}
			if fait {
				continue
			}
			o, err := schemas.ReadFile("sql/" + f.Name())
			if err != nil {
				return err
			}
			if _, err := t.Exec(ctx, string(o)); err != nil {
				return fmt.Errorf("%s : %w", f.Name(), err)
			}
			if _, err := t.Exec(ctx, "insert into migrations (nom) values ($1)", f.Name()); err != nil {
				return err
			}
		}
		return nil
	})
}

func (b *Base) reglage(ctx context.Context, cle, defaut string) string {
	v := defaut
	if err := b.QueryRow(ctx, "select valeur from reglages where cle = $1", cle).Scan(&v); err != nil {
		return defaut
	}
	return v
}

func (b *Base) regle(ctx context.Context, cle, valeur string) error {
	_, err := b.Exec(ctx, "insert into reglages (cle, valeur) values ($1, $2) on conflict (cle) do update set valeur = excluded.valeur", cle, valeur)
	return err
}

func (b *Base) saison(ctx context.Context) int {
	n, err := strconv.Atoi(b.reglage(ctx, "saison", "1"))
	if err != nil || n < 1 {
		return 1
	}
	return n
}
