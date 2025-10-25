# -*- coding: utf-8 -*-
"""
Devoir :
Auteur : Sheila Tsolegnagbo
But    : Jeu Mastermind avec interface Pygame .
Exécution:
    pip install pygame
    python mastermind_pygame.py
"""

import pygame
import random
import sys
import math   # utilisé pour l'animation du label

# ----------------------------
# INITIALISATION / CONSTANTES
# ----------------------------
pygame.init()                         # démarre Pygame
FPS = 60                              # images par seconde

# Règles du jeu
TAILLE_COMBINAISON = 4                # nombre de pastilles à deviner
TENTATIVES_MAX = 10                   # nombre d'essais autorisés

# Taille fenêtre
WIDTH, HEIGHT = 920, 700
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Devoir de Sheila Tsolegnagbo")  # titre demandé

CLOCK = pygame.time.Clock()

# Palette (code, couleur RGB)
PALETTE = [
    ("R", (200, 35, 35)),    # Rouge
    ("V", (30, 170, 40)),    # Vert
    ("B", (35, 95, 215)),    # Bleu
    ("J", (240, 200, 30)),   # Jaune
    ("O", (255, 140, 30)),   # Orange
    ("N", (35, 35, 40)),     # Noir
]

# Polices (compatibles Windows)
# ..
FONT = pygame.font.SysFont("Segoe UI", 16)
FONT_LG = pygame.font.SysFont("Segoe UI", 26, bold=True)
FONT_XL = pygame.font.SysFont("Segoe UI", 34, bold=True)

# ..
LABEL_FONT = pygame.font.SysFont("Times New Roman", 18, bold=True)

# ----------------------------
# LAYOUT / TAILLES AJUSTÉES
# ----------------------------
MARGIN = 24
LEFT_PANEL = pygame.Rect(MARGIN, 110, 440, HEIGHT - 180)
RIGHT_PANEL = pygame.Rect(LEFT_PANEL.right + 20, 110,
                          WIDTH - LEFT_PANEL.right - 20 - MARGIN, HEIGHT - 180)

# tailles des pastilles
SLOT_RADIUS = 22         # pastilles de la proposition courante
PALETTE_RADIUS = 24      # pastilles dans la palette de couleurs
PALETTE_SPACING = 80     # espacement horizontal entre pastilles de la palette

# positions palettes et boutons
PALETTE_Y = HEIGHT - 130       # Y de la palette (au-dessus des boutons)
BUTTON_AREA_Y = HEIGHT - 70    # Y des boutons
BUTTON_W = 120
BUTTON_H = 40
BUTTON_SPACING = 18

# ----------------------------
# UTILITAIRES
# ----------------------------
def lerp(a, b, t):
    """Interpolation linéaire."""
    return a + (b - a) * t

def rgb_from_code(code):
    """Retourne la couleur RGB correspondant au code (R,V,B,J,O,N)."""
    for k, rgb in PALETTE:
        if k == code:
            return rgb
    return (200, 200, 200)

def draw_rounded_rect(surface, rect, color, radius=10, border=0, border_color=(0,0,0)):
    """Dessine un rectangle arrondi (option bordure)."""
    pygame.draw.rect(surface, color, rect, border_radius=radius)
    if border:
        pygame.draw.rect(surface, border_color, rect, border, border_radius=radius)

# ----------------------------
# LOGIQUE DE JEU
# ----------------------------
def generer_combinaison():
    """Génère aléatoirement la combinaison secrète (liste de codes)."""
    return [random.choice([c[0] for c in PALETTE]) for _ in range(TAILLE_COMBINAISON)]

def verifier_combinaison(secret, proposition):
    """
    Compare proposition à secret.
    Renvoie (bien_places, mal_places).
    Méthode en deux passes : biens placés puis bonnes couleurs mal placées.
    """
    bien_places = 0
    mal_places = 0
    secret_restants = []
    prop_restants = []
    for s, p in zip(secret, proposition):
        if s == p:
            bien_places += 1
        else:
            secret_restants.append(s)
            prop_restants.append(p)
    for p in prop_restants:
        if p in secret_restants:
            mal_places += 1
            secret_restants.remove(p)
    return bien_places, mal_places

# ----------------------------
# ETAT DU JEU
# ----------------------------
secret = generer_combinaison()
# print("DEBUG secret:", secret)  # décommente pour debug local
current_guess = []
history = []                    # liste de (proposition, (bp, mp))
message = "Choisis 4 couleurs puis valide"
game_over = False
won = False

# animations simples (scale)
slot_scales = [1.0] * TAILLE_COMBINAISON
slot_timers = [0.0] * TAILLE_COMBINAISON

# animation label : on garde un timer et une amplitude modeste (pixels)
label_anim_time = 0.0
LABEL_BOB_AMPLITUDE = 6      # pixels max de déplacement vertical pour l'oscillation
LABEL_BOB_SPEED = 1.8        # vitesse de l'oscillation

# ----------------------------
# BOUTONS (centrés sous la palette)
# ----------------------------
def make_button(x, y, w, h, label):
    return {"rect": pygame.Rect(x, y, w, h), "label": label, "hover": False, "pressed": False}

buttons_total_w = 3 * BUTTON_W + 2 * BUTTON_SPACING
buttons_start_x = (WIDTH - buttons_total_w) // 2
btn_new = make_button(buttons_start_x, BUTTON_AREA_Y, BUTTON_W, BUTTON_H, "Nouvelle partie")
btn_validate = make_button(buttons_start_x + BUTTON_W + BUTTON_SPACING, BUTTON_AREA_Y, BUTTON_W, BUTTON_H, "Valider")
btn_clear = make_button(buttons_start_x + 2*(BUTTON_W + BUTTON_SPACING), BUTTON_AREA_Y, BUTTON_W, BUTTON_H, "Effacer")

# ----------------------------
# DESSIN : UI
# ----------------------------
def draw_gradient_bg(surface, top=(245,247,250), bottom=(225,230,240)):
    """Dessine un dégradé vertical discret pour l'arrière-plan."""
    h = surface.get_height()
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(lerp(top[0], bottom[0], t))
        g = int(lerp(top[1], bottom[1], t))
        b = int(lerp(top[2], bottom[2], t))
        pygame.draw.line(surface, (r,g,b), (0,y), (surface.get_width(), y))

def draw_ui():
    """Dessine toute l'interface : header, panneaux, contenu, palette et boutons."""
    draw_gradient_bg(SCREEN)
    SCREEN.blit(FONT_XL.render("Mastermind", True, (20,20,30)), (MARGIN, 24))
    SCREEN.blit(FONT.render("Clique sur une couleur ou utilise R V B J O N. Entrée = Valider", True, (60,60,70)), (MARGIN, 62))

    # Panels
    draw_rounded_rect(SCREEN, LEFT_PANEL, (255,255,255), radius=12, border=1, border_color=(220,220,225))
    draw_rounded_rect(SCREEN, RIGHT_PANEL, (255,255,255), radius=12, border=1, border_color=(220,220,225))
    SCREEN.blit(FONT.render("Historique des propositions", True, (40,40,50)), (LEFT_PANEL.x + 16, LEFT_PANEL.y + 12))
    SCREEN.blit(FONT.render("Zone de jeu", True, (40,40,50)), (RIGHT_PANEL.x + 16, RIGHT_PANEL.y + 12))
    SCREEN.blit(FONT.render(f"Tentatives: {len(history)}/{TENTATIVES_MAX}", True, (40,40,50)), (WIDTH - 170, 28))

    draw_history()
    draw_current_guess()
    draw_palette_and_footer()
    draw_buttons()

def draw_history():
    """Dessine l'historique (dernières tentatives) proprement sur le panneau gauche."""
    x = LEFT_PANEL.x + 18
    y = LEFT_PANEL.y + 52
    to_show = history[-10:][::-1]
    for idx, (prop, (bp, mp)) in enumerate(to_show):
        row_y = y + idx * 46
        row_rect = pygame.Rect(x - 6, row_y - 10, LEFT_PANEL.width - 36, 40)
        draw_rounded_rect(SCREEN, row_rect, (248,249,251), radius=8)
        SCREEN.blit(FONT.render(f"{len(history)-idx:2d}", True, (60,60,70)), (x, row_y))
        px = x + 36
        for p in prop:
            pygame.draw.circle(SCREEN, rgb_from_code(p), (px, row_y + 8), 12)
            pygame.draw.circle(SCREEN, (0,0,0), (px, row_y + 8), 12, 1)
            px += 30
        ind_x = LEFT_PANEL.right - 140
        for i in range(bp):
            pygame.draw.circle(SCREEN, (0,0,0), (ind_x + i*12, row_y + 8), 6)
        for i in range(mp):
            cx = ind_x + bp*12 + i*12
            pygame.draw.circle(SCREEN, (255,255,255), (cx, row_y + 8), 6)
            pygame.draw.circle(SCREEN, (0,0,0), (cx, row_y + 8), 1)

def draw_current_guess():
    """
    Label 'Proposition courante' stylé avec Times New Roman gras,
    plus une légère animation verticale pour le faire ressortir.
    Les cercles sont positionnés plus bas pour éviter chevauchement.
    """
    global label_anim_time

    # Calcul animation : timer incrémenté par frame, utilisée pour bobbing vertical
    # Nous voulons un mouvement subtil (petit amplitude), utilisons sin pour oscillation douce.
    label_anim_time += (CLOCK.get_time() / 1000.0) * LABEL_BOB_SPEED
    bob = math.sin(label_anim_time) * LABEL_BOB_AMPLITUDE  # oscillation -6..+6
    # Nous préférons une montée nette (label légèrement "monté"), donc on utilise la valeur positive
    # comme une petite translation vers le haut : offset = -abs(bob) -> va monter et retomber doucement.
    offset = -abs(bob)

    # Position du label (remontée légère grâce à offset)
    label_x = RIGHT_PANEL.x + 18
    label_y_base = RIGHT_PANEL.y + 50   # position de base (comme avant)
    label_y = label_y_base + int(offset)   # applique l'animation verticale (montée subtile)

    # Rendu du label en Times New Roman gras (police LABEL_FONT)
    label_surf = LABEL_FONT.render("Proposition courante :", True, (40,40,50))
    SCREEN.blit(label_surf, (label_x, label_y))

    # Pastilles : placées plus bas que le label (évite recouvrement)
    y = label_y_base + 48   # on garde la base plus bas pour avoir toujours suffisamment d'espace
    spacing = 80
    start_x = RIGHT_PANEL.x + RIGHT_PANEL.width // 2 - ((TAILLE_COMBINAISON - 1) * spacing) // 2
    for i in range(TAILLE_COMBINAISON):
        cx = start_x + i * spacing
        scale = slot_scales[i]
        r = int(SLOT_RADIUS * scale)
        pygame.draw.circle(SCREEN, (250,250,250), (cx, y), r + 6)
        pygame.draw.circle(SCREEN, (200,200,200), (cx, y), r + 6, 2)
        if i < len(current_guess):
            code = current_guess[i]
            pygame.draw.circle(SCREEN, rgb_from_code(code), (cx, y), r)
            pygame.draw.circle(SCREEN, (15,15,15), (cx, y), r, 1)
            lab = FONT.render(code, True, (255,255,255) if code != "J" else (10,10,10))
            SCREEN.blit(lab, (cx - lab.get_width()//2, y - lab.get_height()//2))
        else:
            pygame.draw.circle(SCREEN, (245,245,248), (cx, y), r)
            pygame.draw.circle(SCREEN, (200,200,200), (cx, y), r, 1)

def draw_palette_and_footer():
    """
    Palette centrée en bas (PALETTE_Y) : position calculée automatiquement grâce à PALETTE_SPACING.
    Footer message placé sous la palette (entre palette et boutons) pour être toujours visible.
    """
    n = len(PALETTE)
    total_width = (n - 1) * PALETTE_SPACING
    start_x = (WIDTH - total_width) // 2
    x = start_x
    for code, rgb in PALETTE:
        center = (x, PALETTE_Y)
        pygame.draw.circle(SCREEN, (255,255,255), center, PALETTE_RADIUS)
        pygame.draw.circle(SCREEN, rgb, center, PALETTE_RADIUS - 2)
        pygame.draw.circle(SCREEN, (220,220,220), center, PALETTE_RADIUS - 2, 2)
        lab = FONT.render(code, True, (255,255,255) if code != "J" else (10,10,10))
        SCREEN.blit(lab, (center[0] - lab.get_width()//2, center[1] - lab.get_height()//2))
        x += PALETTE_SPACING

    # Footer message centré entre palette et boutons (toujours visible)
    footer_msg = FONT.render(message, True, (40,40,50))
    footer_x = (WIDTH - footer_msg.get_width()) // 2
    footer_y = PALETTE_Y + PALETTE_RADIUS + 6
    SCREEN.blit(footer_msg, (footer_x, footer_y))

def draw_buttons():
    """Dessine trois boutons centrés (horizontaux) sous la palette."""
    for b in (btn_new, btn_validate, btn_clear):
        rect = b["rect"]
        if b is btn_new:
            base = (90,170,110)
        elif b is btn_validate:
            base = (60,130,190)
        else:
            base = (190,80,80)
        color = tuple(max(0, int(c * 0.9)) if b["pressed"] else (min(255, int(c * 1.03)) if b["hover"] else c) for c in base)
        draw_rounded_rect(SCREEN, rect, color, radius=10)
        lab = FONT.render(b["label"], True, (255,255,255))
        SCREEN.blit(lab, (rect.centerx - lab.get_width()//2, rect.centery - lab.get_height()//2))

# ----------------------------
# ACTIONS / INTERACTIONS
# ----------------------------
def start_new_game():
    """Réinitialise l'état complet pour démarrer une nouvelle partie."""
    global secret, current_guess, history, message, game_over, won, slot_scales, slot_timers, label_anim_time
    secret = generer_combinaison()
    current_guess = []
    history = []
    message = "Nouvelle partie — bonne chance !"
    game_over = False
    won = False
    slot_scales = [1.0] * TAILLE_COMBINAISON
    slot_timers = [0.0] * TAILLE_COMBINAISON
    label_anim_time = 0.0
    # print("DEBUG secret:", secret)  # décommenter pour debug local

def add_color_to_guess(code):
    """Ajoute une couleur à la proposition courante si de la place est disponible."""
    global message
    if game_over:
        message = "La partie est terminée. Clique 'Nouvelle partie'."
        return
    if len(current_guess) < TAILLE_COMBINAISON:
        current_guess.append(code)
        idx = len(current_guess) - 1
        slot_scales[idx] = 1.2
        slot_timers[idx] = 0.12
        message = f"Couleur {code} ajoutée."
    else:
        message = "Proposition pleine. Valide ou efface."

def handle_validate():
    """Valide la proposition, ajoute aux historiques et met à jour l'état (victoire/perdu...)."""
    global current_guess, history, message, game_over, won
    if game_over:
        message = "Partie terminée. Clique 'Nouvelle partie'."
        return
    if len(current_guess) != TAILLE_COMBINAISON:
        message = f"Il faut {TAILLE_COMBINAISON} couleurs avant de valider."
        return
    bp, mp = verifier_combinaison(secret, current_guess)
    history.append((current_guess.copy(), (bp, mp)))
    if bp == TAILLE_COMBINAISON:
        game_over = True
        won = True
        message = "Félicitations ! Tu as trouvé la combinaison."
    else:
        if len(history) >= TENTATIVES_MAX:
            game_over = True
            won = False
            message = f"Tu as utilisé toutes les tentatives — la combinaison était {''.join(secret)}"
        else:
            message = f"{bp} bien placés, {mp} mal placés. Continue..."
    current_guess = []

def handle_clear():
    """Efface la proposition courante (vide la sélection en cours)."""
    global current_guess, message
    current_guess = []
    message = "Proposition effacée."

# ----------------------------
# HIT TEST (palette)
# ----------------------------
def palette_hit_test(pos):
    """Teste si un clic est sur une pastille de la palette; retourne le code ou None."""
    n = len(PALETTE)
    total_width = (n - 1) * PALETTE_SPACING
    start_x = (WIDTH - total_width) // 2
    x = start_x
    for code, rgb in PALETTE:
        cx, cy = x, PALETTE_Y
        dx = pos[0] - cx
        dy = pos[1] - cy
        if dx*dx + dy*dy <= PALETTE_RADIUS * PALETTE_RADIUS:
            return code
        x += PALETTE_SPACING
    return None

# ----------------------------
# BOUCLE PRINCIPALE
# ----------------------------
def main_loop():
    """Boucle principale : gestion événements, mise à jour animations, rendu."""
    global message, label_anim_time
    running = True
    while running:
        dt = CLOCK.tick(FPS) / 1000.0

        # --- événements ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # ---- MOUSE BUTTON DOWN : on exécute l'action immédiatement si on clique sur un bouton.
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos
                # palette
                code = palette_hit_test(pos)
                if code:
                    add_color_to_guess(code)

                # boutons : marque 'pressed' et exécute l'action immédiatement (évite le problème
                # où le mouseup arrive en dehors du bouton)
                for b in (btn_new, btn_validate, btn_clear):
                    if b["rect"].collidepoint(pos):
                        b["pressed"] = True
                        # action immédiate sur le down (plus réactif)
                        if b is btn_new:
                            start_new_game()
                        elif b is btn_validate:
                            handle_validate()
                        elif b is btn_clear:
                            handle_clear()

            # ---- MOUSE BUTTON UP : seulement remettre l'état 'pressed' à False
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                # remise à False des boutons (pas d'appel d'action ici pour éviter double-trigger)
                for b in (btn_new, btn_validate, btn_clear):
                    if b["pressed"]:
                        b["pressed"] = False

            elif event.type == pygame.MOUSEMOTION:
                pos = event.pos
                for b in (btn_new, btn_validate, btn_clear):
                    b["hover"] = b["rect"].collidepoint(pos)

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    handle_validate()
                elif event.key == pygame.K_BACKSPACE:
                    if current_guess:
                        current_guess.pop()
                else:
                    ch = event.unicode.upper()
                    codes = [c[0] for c in PALETTE]
                    if ch in codes:
                        add_color_to_guess(ch)

        # --- animations (scale retour) ---
        for i in range(TAILLE_COMBINAISON):
            if slot_timers[i] > 0:
                slot_timers[i] -= dt
                slot_scales[i] = lerp(slot_scales[i], 1.0, min(1.0, dt * 10))
            else:
                slot_scales[i] = lerp(slot_scales[i], 1.0, min(1.0, dt * 6))

        # --- rendu ---
        SCREEN.fill((240,240,245))
        draw_ui()

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((10,10,10,120))
            SCREEN.blit(overlay, (0,0))
            title = "GAGNÉ !" if won else "PERDU"
            txt = FONT_XL.render(title, True, (255,255,255))
            SCREEN.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 - 40))
            sub = FONT.render("Clique 'Nouvelle partie' pour rejouer.", True, (255,255,255))
            SCREEN.blit(sub, (WIDTH//2 - sub.get_width()//2, HEIGHT//2 + 8))

        pygame.display.flip()

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main_loop()

