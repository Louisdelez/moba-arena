-- Compte Epicube : le meme compte ouvre Epicube Hub et Moba Arena. Le mot de passe reste chez Epicube, rien n'en arrive ici.
-- Un compte Epicube a pour identifiant « epicube:... », qu'aucune inscription ordinaire ne peut prendre, et un mot de passe vide, que rien n'ouvre.
alter table comptes add column epicube uuid unique;
alter table comptes alter column mot_de_passe set default '', alter column secours set default '';
