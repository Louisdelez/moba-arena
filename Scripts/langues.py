"""Les langues du jeu. Le jeu est ecrit en francais ; Content/Moba/Donnees/langues/en.txt donne l'anglais, une ligne par texte : francais, tabulation, anglais.

  python langues.py manque [-o fichier] [--source dossier]   textes du code qui n'ont pas encore d'anglais, numerotes
  python langues.py ajoute numerote.fr.txt numerote.en.txt   range des traductions numerotees dans en.txt
  python langues.py verifie [--source dossier]               chiffres, marques %s et lignes en trop

Dans un texte a trous (%s, %d, %.1f), l'anglais reprend les trous par leur rang : %1, %2... et {1|game|games} choisit le singulier ou le pluriel selon le trou 1."""
import json, os, re, sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FICHIER = os.path.join(RACINE, 'Content', 'Moba', 'Donnees', 'langues', 'en.txt')
LIT = re.compile(r'TEXT\("((?:[^"\\]|\\.)*)"\)')
COLLES = re.compile(r'TEXT\("(?:[^"\\]|\\.)*"\)(?:\s*TEXT\("(?:[^"\\]|\\.)*"\))*')
TROU = re.compile(r'%(?:%|[-+0#]*\d*(?:\.\d+)?(?:ls|lld|llu|[sdifguxXc]))')
# Fichiers d'outils : rien de ce qu'ils ecrivent ne se voit en jeu
HORS = {'MobaLangue.cpp', 'MobaTerresEssai.cpp', 'MobaMondeCommandlet.cpp', 'MobaBetesOutil.cpp', 'MobaStudio.cpp', 'MobaTerresVisite.cpp', 'MobaPaysage.cpp', 'MobaBeteAnim.cpp', 'MobaParticules.cpp', 'MobaBanc.cpp', 'MobaMarche.cpp', 'MobaPrevu.cpp', 'MobaSon.cpp'}
# Appels dont les textes ne sont jamais montres
MUETS = ('UE_LOG', 'FParse::Value', 'FParse::Param', 'LoadObject', 'LoadClass', 'Moba::Sound', 'Moba::Sound2D', 'Moba::Mesh', 'Tex', 'TexTenue', 'Glyph', 'Slice', 'Trois', 'Signe', 'Image', 'Couvre', 'Son', 'GConfig->', 'IConsoleManager', 'SetScalarParameterValue',
         'SetVectorParameterValue', 'SetTextureParameterValue', 'CreateDefaultSubobject', 'Decor', 'Pose', 'AppendFont', 'Exec', 'checkf', 'ensureMsgf', 'TryGetStringField', 'TryGetNumberField', 'TryGetBoolField', 'TryGetArrayField', 'TryGetObjectField', 'HasField')


def sans_muets(t):
    """Retire les commentaires et les appels dont les textes restent dans le code."""
    out, i, n = [], 0, len(t)
    muet = re.compile(r'(?<![A-Za-z0-9_])(?:' + '|'.join(re.escape(m) for m in MUETS) + r')\s*(?:<[^<>()]*>)?\(')
    while i < n:
        c = t[i]
        if c == '"':
            j = i + 1
            while j < n and t[j] != '"': j += 2 if t[j] == '\\' else 1
            out.append(t[i:j + 1]); i = j + 1; continue
        if t.startswith('//', i):
            j = t.find('\n', i); i = n if j < 0 else j; continue
        if t.startswith('/*', i):
            j = t.find('*/', i); i = n if j < 0 else j + 2; continue
        m = muet.match(t, i) if (c.isalpha()) and (i == 0 or not (t[i - 1].isalnum() or t[i - 1] == '_')) else None
        if m:
            k, j = 1, m.end()
            while j < n and k:
                if t[j] == '"':
                    j += 1
                    while j < n and t[j] != '"': j += 2 if t[j] == '\\' else 1
                elif t[j] == '(': k += 1
                elif t[j] == ')': k -= 1
                j += 1
            out.append('0'); i = j; continue
        out.append(c); i += 1
    return ''.join(out)


def decode(x): return x.replace('\\"', '"').replace('\\\\', '\\')


def visible(x):
    """Un texte pour quelqu'un, pas un nom de fichier ni un reglage."""
    m = TROU.sub(' ', x)
    if not re.search(r'[A-Za-zÀ-ÿœŒ]{2,}', m): return None
    if re.search(r'^(/|-|T_|S_|SM_|SK_|M_|MI_|AN_|C_)|\.(ini|txt|json|bin|png|uasset|html|bat|log|ttf|obj|md)$|::|=\S*%|^[a-z0-9_./-]+$|_[A-Za-z0-9]', x): return False if ' ' not in x and not re.search('[à-ÿ]', x) else True
    if ' ' in x.strip() or re.search('[À-ÿœŒ’]', x): return True
    return 'mot'


def releve(source):
    """{texte: fichier}, puis les mots seuls dont on n'est pas sur."""
    sur, doute = {}, {}
    for f in sorted(os.listdir(source)):
        if f in HORS or not f.endswith(('.cpp', '.h', '.inl')): continue
        t = sans_muets(open(os.path.join(source, f), encoding='utf-8-sig').read().replace('\r\n', '\n'))
        # deux textes colles par le compilateur n'en font qu'un
        for m in COLLES.finditer(t):
            x = ''.join(decode(y) for y in LIT.findall(m.group(0))); v = visible(x)
            if v is True: sur.setdefault(x, f)
            elif v == 'mot': doute.setdefault(x, f)
    for nom in ('lice.json', 'nuee.json'):
        d = json.load(open(os.path.join(RACINE, 'Content', 'Moba', 'Donnees', nom), encoding='utf-8'))
        def va(o, cle=''):
            if isinstance(o, dict):
                for k, v in o.items(): va(v, k)
            elif isinstance(o, list):
                for v in o: va(v, cle)
            elif isinstance(o, str):
                v = visible(o)
                if v is True: sur.setdefault(o, nom + ':' + cle)
                elif v == 'mot' and cle.lower() in ('nom', 'titre', 'texte', 'dit', 'desc'): sur.setdefault(o, nom + ':' + cle)
        va(d)
    return sur, {k: v for k, v in doute.items() if k not in sur}


def lit():
    d = {}
    if os.path.exists(FICHIER):
        for l in open(FICHIER, encoding='utf-8').read().split('\n'):
            if l and not l.startswith('#') and '\t' in l:
                a, b = l.split('\t', 1); d[a.replace('\\n', '\n')] = b.replace('\\n', '\n')
    return d


def ecrit(d):
    os.makedirs(os.path.dirname(FICHIER), exist_ok=True)
    with open(FICHIER, 'w', encoding='utf-8', newline='\n') as f:
        f.write('# Moba Arena : anglais. Une ligne par texte : francais, tabulation, anglais. Voir Scripts/langues.py\n')
        for k in sorted(d): f.write(k.replace('\n', '\\n') + '\t' + d[k].replace('\n', '\\n') + '\n')


def fautes(fr, en):
    """Ce qui cloche dans une traduction."""
    r = []; tr = [m for m in TROU.findall(fr) if m != '%%']
    rangs = {int(x) for x in re.findall(r'%(\d)', en)} | {int(x) for x in re.findall(r'\{(\d)\|', en)}
    if tr and rangs - set(range(1, len(tr) + 1)): r.append('trou inconnu')
    # un %s colle a un mot (« jour%s ») n'est que la marque du pluriel : l'anglais a la sienne
    pluriel = {i + 1 for i, m in enumerate(m for m in TROU.finditer(fr) if m.group(0) != '%%') if m.start() and fr[m.start() - 1].isalpha()}
    if tr and set(range(1, len(tr) + 1)) - rangs - pluriel: r.append('trou oublie')
    if not tr:
        nf, ne = (sorted(re.findall(r'\d+', re.sub(r'(?<=\d)[   ,](?=\d)', '.', x))) for x in (fr, en))
        if nf != ne: r.append('chiffres %s / %s' % (nf, ne))
    if re.search('[àâçèêëîïôùûœ«»]', en) and not re.search(r'[A-Z]\S*[àâçèêëîïôùûœ]', en): r.append('accents')
    if not en.strip(): r.append('vide')
    return r


if __name__ == '__main__':
    a = sys.argv[1:]; quoi = a[0] if a else ''
    src = a[a.index('--source') + 1] if '--source' in a else os.path.join(RACINE, 'Source', 'MobaArena')
    if quoi == 'manque':
        sur, doute = releve(src); d = lit(); L = [(k, f) for k, f in sur.items() if k not in d]; M = [(k, f) for k, f in doute.items() if k not in d]
        if '-o' in a:
            with open(a[a.index('-o') + 1], 'w', encoding='utf-8', newline='\n') as f:
                for i, (k, x) in enumerate(L): f.write('%04d|%s\n' % (i, k.replace('\n', '\\n')))
        par = {}
        for k, f in L: par[f] = par.get(f, 0) + 1
        print(len(sur), 'textes,', len(L), 'sans anglais,', len(M), 'mots seuls a trancher'); print(par)
    elif quoi == 'ajoute':
        fr = dict(l.split('|', 1) for l in open(a[1], encoding='utf-8').read().split('\n') if '|' in l); en = dict(l.split('|', 1) for l in open(a[2], encoding='utf-8').read().split('\n') if '|' in l); d = lit(); n = 0
        for k, v in fr.items():
            if k not in en: print('manque', k, v[:80]); continue
            x, y = v.replace('\\n', '\n'), en[k].replace('\\n', '\n').strip() if not v.endswith(' ') and not v.startswith(' ') else en[k].replace('\\n', '\n')
            p = fautes(x, y)
            if p: print(k, p, '|', x[:110], '|', y[:110])
            d[x] = y; n += 1
        for k in en:
            if k not in fr: print('en trop', k)
        ecrit(d); print(n, 'ranges,', len(d), 'en tout')
    elif quoi == 'verifie':
        sur, doute = releve(src); d = lit(); k = [x for x in sur if x not in d]; print(len(d), 'traductions,', len(k), 'manquent :'); print('\n'.join('  ' + x[:150] for x in k[:60]))
        for x, y in d.items():
            p = fautes(x, y)
            if p: print(p, '|', x[:110], '|', y[:110])
    else: print(__doc__)
