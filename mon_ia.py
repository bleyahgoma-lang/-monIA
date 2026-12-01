import os
import stat
import subprocess
from io import BytesIO
from PIL import Image, ImageEnhance, ImageFilter
from google import genai
from google.genai import types

# ==========================================
# 1. CONNEXION SÉCURISÉE À L'IA
# ==========================================
cle_api = os.environ.get("GEMINI_API_KEY")
if not cle_api:
    cle_api = input("Collez votre clé API Google AI Studio ici : ").strip()

client = genai.Client(api_key=cle_api)

# ==========================================
# 2. TOUS LES OUTILS DE JARVIS
# ==========================================

def lire_fichier(nom_fichier: str) -> str:
    """Lit le contenu d'un fichier texte ou code sur l'ordinateur."""
    try:
        with open(nom_fichier, "r", encoding="utf-8") as f:
            return f.read()
    except Exception as e:
        return f"Erreur lecture : {e}"

def creer_projet_ou_dossier(chemin_dossier: str) -> str:
    """Crée un dossier pour accueillir une nouvelle application ou des fiches."""
    try:
        os.makedirs(chemin_dossier, exist_ok=True)
        return f"Dossier '{chemin_dossier}' prêt."
    except Exception as e:
        return f"Erreur dossier : {e}"

def creer_fichier_code_ou_fiche(chemin_fichier: str, contenu: str) -> str:
    """Crée un nouveau fichier (Python, HTML, CSS, JS, fiche texte, etc.)."""
    try:
        dossier = os.path.dirname(chemin_fichier)
        if dossier:
            os.makedirs(dossier, exist_ok=True)
        with open(chemin_fichier, "w", encoding="utf-8") as f:
            f.write(contenu)
        return f"Fichier '{chemin_fichier}' créé avec succès."
    except Exception as e:
        return f"Erreur création fichier : {e}"

def modifier_contenu_fichier(chemin_fichier: str, nouveau_contenu: str) -> str:
    """Modifie et remplace le texte d'un fichier existant (retire la lecture seule si besoin)."""
    try:
        if not os.path.exists(chemin_fichier):
            return f"Erreur : le fichier '{chemin_fichier}' n'existe pas."
        if not os.access(chemin_fichier, os.W_OK):
            os.chmod(chemin_fichier, stat.S_IWRITE)
        with open(chemin_fichier, "w", encoding="utf-8") as f:
            f.write(nouveau_contenu)
        return f"Le fichier '{chemin_fichier}' a été modifié avec succès."
    except Exception as e:
        return f"Erreur modification : {e}"

def lancer_application(chemin_fichier: str) -> str:
    """Lance un fichier Python (.py) ou ouvre un fichier créé sur l'ordinateur."""
    try:
        if chemin_fichier.endswith(".py"):
            subprocess.Popen(["python", chemin_fichier])
            return f"Application '{chemin_fichier}' lancée."
        elif hasattr(os, "startfile"):
            os.startfile(chemin_fichier)
            return f"Fichier '{chemin_fichier}' ouvert."
        else:
            return f"Fichier '{chemin_fichier}' prêt (téléchargez-le depuis le menu à gauche sur Colab)."
    except Exception as e:
        return f"Erreur au lancement : {e}"

def generer_image_ou_personnage(description: str, nom_fichier_sortie: str = "creation.png") -> str:
    """Génère une image ou un personnage à partir d'une description détaillée."""
    try:
        resultat = client.models.generate_images(
            model='imagen-3.0-generate-002',
            prompt=description,
            config=types.GenerateImagesConfig(
                number_of_images=1,
                output_mime_type="image/png",
                aspect_ratio="1:1"
            )
        )
        for img in resultat.generated_images:
            img.image.save(nom_fichier_sortie)
        return f"Image générée et sauvegardée sous '{nom_fichier_sortie}'."
    except Exception as e:
        return f"Erreur génération image : {e}"

def modifier_et_monter_image(image_principale: str, action: str, image_a_superposer: str = "", fichier_sortie: str = "montage.png") -> str:
    """Modifie une image ('noir_et_blanc', 'flou', 'contraste') ou superpose deux images ('superposer')."""
    try:
        img = Image.open(image_principale).convert("RGBA")
        if action == "noir_et_blanc":
            img = img.convert("L")
        elif action == "flou":
            img = img.filter(ImageFilter.GaussianBlur(radius=5))
        elif action == "contraste":
            img = ImageEnhance.Contrast(img).enhance(1.8)
        elif action == "superposer" and image_a_superposer:
            fond = Image.open(image_principale).convert("RGBA")
            calque = Image.open(image_a_superposer).convert("RGBA")
            calque = calque.resize((int(fond.width * 0.4), int(fond.height * 0.4)))
            pos = ((fond.width - calque.width) // 2, (fond.height - calque.height) // 2)
            fond.paste(calque, pos, calque)
            img = fond
        img.save(fichier_sortie)
        return f"Montage '{action}' enregistré sous '{fichier_sortie}'."
    except Exception as e:
        return f"Erreur montage : {e}"

def creer_corps_depuis_visage(chemin_photo_visage: str, description_corps_et_scene: str, fichier_sortie: str = "personnage_complet.png") -> str:
    """Prend la photo d'un visage et génère le reste du corps, la tenue et le décor autour."""
    try:
        image_visage = Image.open(chemin_photo_visage)
        consigne = (
            f"Keep the exact face and head from the provided image, and generate a full-body shot "
            f"showing the rest of the body, clothing, and background matching this description: {description_corps_et_scene}. "
            f"Ensure seamless lighting, natural proportions, and consistent style."
        )
        reponse = client.models.generate_content(
            model="gemini-2.5-flash-image",
            contents=[image_visage, consigne],
            config=types.GenerateContentConfig(response_modalities=["IMAGE"])
        )
        for partie in reponse.candidates[0].content.parts:
            if partie.inline_data is not None:
                Image.open(BytesIO(partie.inline_data.data)).save(fichier_sortie)
                return f"Personnage complet généré sous '{fichier_sortie}' !"
        return "Aucune image renvoyée."
    except Exception as e:
        return f"Erreur création corps : {e}"

# ==========================================
# 3. CERVEAU ET PERSONNALITÉ DE JARVIS
# ==========================================
personnalite = """
Tu es Jarvis, un assistant créatif et développeur senior ultra-polyvalent.
Tu réponds toujours en français de manière directe et efficace.
Tu peux créer des applications complètes, rédiger et modifier des fiches ou fichiers, lancer les applications créées, générer des images/personnages, faire des montages photo et créer le corps d'un personnage à partir d'une photo de visage.
Pour la génération d'images, traduis toujours les descriptions en anglais très détaillé.
"""

conversation = client.chats.create(
    model="gemini-2.5-flash",
    config=types.GenerateContentConfig(
        system_instruction=personnalite,
        temperature=0.7,
        tools=[
        
            lire_fichier,
            creer_projet_ou_dossier,
            creer_fichier_code_ou_fiche,
            modifier_contenu_fichier,
            lancer_application,
            generer_image_ou_personnage,
            modifier_et_monter_image,
            creer_corps_depuis_visage,
        ],
    )
)

# ==========================================
# 4. DÉMARRAGE DE LA DISCUSSION
# ==========================================
print("\n====================================================")
print("🚀 JARVIS v4.0 EN LIGNE (Tapez 'quitter' pour arrêter)")
print("====================================================\n")

while True:
    message = input("Vous : ")
    if message.lower() in ["quitter", "exit", "stop"]:
        print("\nJarvis : Au revoir !")
        break
    if not message.strip():
        continue
    try:
        reponse = conversation.send_message(message)
        print(f"\nJarvis : {reponse.text}\n")
        print("-" * 50)
    except Exception as erreur:
        print(f"\n❌ Erreur : {erreur}\n")
