#![windows_subsystem = "windows"]

use std::{collections::{BTreeMap, BTreeSet}, fs, path::PathBuf, sync::Mutex};
use tauri::{http::Response, Manager, State, Theme, WebviewUrl, WebviewWindowBuilder};

struct Etat {
    images: Vec<PathBuf>,
    cochees: Mutex<BTreeSet<String>>,
    commentaires: Mutex<BTreeMap<String, String>>,
}

const COCHEES: &str = "cochees.txt"; // un nom d'image par ligne
const COMMENTAIRES: &str = "commentaires.txt"; // nom d'image, tabulation, commentaire

/// Un fichier a cote du programme.
fn fichier(nom: &str) -> PathBuf {
    std::env::current_exe().unwrap().with_file_name(nom)
}

fn lit(nom: &str) -> String {
    fs::read_to_string(fichier(nom)).unwrap_or_default()
}

/// Ecrit a part puis remplace : le fichier n'est jamais a moitie ecrit.
fn ecrit(nom: &str, lignes: impl Iterator<Item = String>) -> Result<(), String> {
    let neuf = fichier(nom).with_extension("tmp");
    fs::write(&neuf, lignes.map(|l| l + "\r\n").collect::<String>())
        .and_then(|_| fs::rename(&neuf, fichier(nom)))
        .map_err(|e| e.to_string())
}

fn nom(image: &PathBuf) -> String {
    image.file_name().unwrap_or_default().to_string_lossy().into_owned()
}

#[tauri::command]
fn liste(etat: State<Etat>) -> (Vec<usize>, BTreeMap<usize, String>) {
    let (cochees, commentaires) = (etat.cochees.lock().unwrap(), etat.commentaires.lock().unwrap());
    let noms = || etat.images.iter().map(nom).enumerate();
    (
        noms().filter(|(_, n)| cochees.contains(n)).map(|(i, _)| i).collect(),
        noms().filter_map(|(i, n)| commentaires.get(&n).map(|c| (i, c.clone()))).collect(),
    )
}

#[tauri::command]
fn coche(etat: State<Etat>, n: usize, oui: bool) -> Result<(), String> {
    let image = nom(etat.images.get(n).ok_or("image inconnue")?);
    let mut cochees = etat.cochees.lock().unwrap();
    let mut neuves = cochees.clone();
    if oui { neuves.insert(image); } else { neuves.remove(&image); }
    ecrit(COCHEES, neuves.iter().cloned())?;
    *cochees = neuves;
    Ok(())
}

#[tauri::command]
fn commente(etat: State<Etat>, n: usize, texte: String) -> Result<(), String> {
    let image = nom(etat.images.get(n).ok_or("image inconnue")?);
    let texte = texte.replace(['\t', '\r', '\n'], " ");
    let mut commentaires = etat.commentaires.lock().unwrap();
    let mut neufs = commentaires.clone();
    if texte.trim().is_empty() { neufs.remove(&image); } else { neufs.insert(image, texte); }
    ecrit(COMMENTAIRES, neufs.iter().map(|(i, c)| format!("{i}\t{c}")))?;
    *commentaires = neufs;
    Ok(())
}

fn main() {
    // les images sont dans le dossier « images », a cote du programme
    let mut images: Vec<_> = fs::read_dir(fichier("images"))
        .map(|d| d.flatten().map(|f| f.path()).filter(|p| p.extension().is_some_and(|e| e == "png")).collect())
        .unwrap_or_default();
    images.sort();
    let cochees = lit(COCHEES).lines().map(String::from).collect();
    let commentaires = lit(COMMENTAIRES).lines().filter_map(|l| l.split_once('\t')).map(|(i, c)| (i.into(), c.into())).collect();
    // « Visionneuse.exe 12 » s'ouvre sur l'image 12
    let depart = std::env::args().nth(1).and_then(|a| a.parse().ok()).unwrap_or(1).clamp(1, images.len().max(1)) - 1;
    let debut = format!("window.NOMBRE = {}; window.DEPART = {depart}", images.len());

    tauri::Builder::default()
        .manage(Etat { images, cochees: Mutex::new(cochees), commentaires: Mutex::new(commentaires) })
        .invoke_handler(tauri::generate_handler![liste, coche, commente])
        // http://image.localhost/12 : la treizieme image
        .register_uri_scheme_protocol("image", |contexte, demande| {
            let etat = contexte.app_handle().state::<Etat>();
            let numero = demande.uri().path().trim_start_matches('/').parse::<usize>().ok();
            match numero.and_then(|n| etat.images.get(n)).and_then(|f| fs::read(f).ok()) {
                Some(octets) => Response::builder()
                    .header("Content-Type", "image/png")
                    .header("Cache-Control", "max-age=600")
                    .body(octets)
                    .unwrap(),
                None => Response::builder().status(404).body(Vec::new()).unwrap(),
            }
        })
        .setup(move |app| {
            WebviewWindowBuilder::new(app, "main", WebviewUrl::default())
                .title("Moba Arena")
                .theme(Some(Theme::Dark))
                .maximized(true)
                .initialization_script(&debut)
                .build()?;
            Ok(())
        })
        .run(tauri::generate_context!())
        .unwrap();
}
