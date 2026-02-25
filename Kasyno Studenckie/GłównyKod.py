import os
import sys
import random
import pygame
from time import time
from datetime import datetime

#Kolor lekko szarawy
TEXT_COLOR = (200, 200, 200)


#Metoda zapisuje logi wymiany tokenów <-> pieniędzy, dopisując imię gracza do pliku tekstowego
def save_balance_history_exchange(player_name: str, game_name: str, tokens_change: int, money_change: int):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    if tokens_change > 0 and money_change < 0:
        # wymieniono pieniądze na żetony
        log_entry = f"[{timestamp}] [{player_name}] [{game_name}] wymieniono {-money_change} zł za {tokens_change} żetonów\n"
    elif tokens_change < 0 and money_change > 0:
        # wymieniono żetony na pieniądze
        log_entry = f"[{timestamp}] [{player_name}] [{game_name}] wymieniono {-tokens_change} żetonów za {money_change} zł\n"
    else:
        return  # nieprawidłowa transakcja

    file_path = os.path.join(base_path, "historia_zmian.txt")
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(log_entry)

#Metoda zapisuje zdarzenia związane z tokenami w grach (wygrana/przegrana) do pliku tekstowego
def save_balance_history(player_name: str, game_name: str, action: str, tokens_change: int):
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] [{player_name}] [{game_name}] {action} {tokens_change} żetonów\n"

    file_path = os.path.join(base_path, "historia_zmian.txt")
    with open(file_path, "a", encoding="utf-8") as f:
        f.write(log_entry)

#inicjalizacja gry
pygame.init()
clock = pygame.time.Clock()

try:
    base_path = os.path.dirname(__file__)
except NameError:
    base_path = os.getcwd()

#Ustawianie ekranu gry
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
screen_width, screen_height = screen.get_size()
pygame.display.set_caption("Studenckie Kasyno")

# Funkcje skalujące
def sw(pixels):
    return int(screen_width * (pixels / 1920))

def sh(pixels):
    return int(screen_height * (pixels / 1080))

# Fonty
font_large = pygame.font.SysFont("arial", sh(60))
font_med   = pygame.font.SysFont("arial", sh(30))
font_small = pygame.font.SysFont("arial", sh(24))
font_huge  = pygame.font.SysFont("arial", sh(250))


class Balans:
    def __init__(self):
        bal_img_path = os.path.join(base_path, "balans.png")
        balans_img = pygame.image.load(bal_img_path).convert_alpha()
        self.bal_img = pygame.transform.scale(
            balans_img,
            (int(screen_width * 0.15), int(screen_height * 0.27))
        )

        self.balance_pos = (
            screen_width - self.bal_img.get_width() - 20,
            screen_height - self.bal_img.get_height() - 20
        )
        self.money_offset = (self.bal_img.get_width() * 0.5, self.bal_img.get_height() * 0.33)
        self.tokens_offset = (self.bal_img.get_width() * 0.5, self.bal_img.get_height() * 0.62)

        # Domyślne wartości budżetu
        self.money = 5000
        self.tokens = 0

    def draw(self, surface):
        x, y = self.balance_pos
        surface.blit(self.bal_img, (x, y))
        m_text = font_med.render(str(int(self.money)), True, (255, 255, 255))
        t_text = font_med.render(str(self.tokens), True, (255, 255, 255))
        surface.blit(m_text, (x + self.money_offset[0], y + self.money_offset[1]))
        surface.blit(t_text, (x + self.tokens_offset[0], y + self.tokens_offset[1]))

#Klasa przechowująca informacje o graczach i o ich balansach (dzięki dziedziczeniu z Balans)
class Gracz(Balans):
    def __init__(self, name: str):
        super().__init__()  # inicjalizuje Balans
        self.name = name


class MainMenu:
    def __init__(self, manager):
        self.manager = manager

        bg_img = os.path.join(base_path, "kasyno.png")
        self.background = pygame.transform.smoothscale(
            pygame.image.load(bg_img).convert(), (screen_width, screen_height)
        )

        slot_path     = os.path.join(base_path, "slotmachinebutton.png")
        ttt_path      = os.path.join(base_path, "kolkoikrzyzykbutton.png")
        roulette_path = os.path.join(base_path, "ruletkabutton.png")
        dice_path     = os.path.join(base_path, "grawkoscibutton.png")
        exchange_path = os.path.join(base_path, "wymianazetonowbutton.png")

        self.slot_img     = pygame.transform.smoothscale(pygame.image.load(slot_path).convert_alpha(), (sw(400), sh(200)))
        self.ttt_img      = pygame.transform.smoothscale(pygame.image.load(ttt_path).convert_alpha(), (sw(400), sh(200)))
        self.roulette_img = pygame.transform.smoothscale(pygame.image.load(roulette_path).convert_alpha(), (sw(500), sh(180)))
        self.dice_img     = pygame.transform.smoothscale(pygame.image.load(dice_path).convert_alpha(), (sw(400), sh(200)))
        self.exchange_img = pygame.transform.smoothscale(pygame.image.load(exchange_path).convert_alpha(), (sw(400), sh(200)))

        start_y = sh(40)
        spacing = sh(10)

        self.slot_rect     = self.slot_img.get_rect(midtop=(screen_width // 2, start_y))
        self.ttt_rect      = self.ttt_img.get_rect(midtop=(screen_width // 2, self.slot_rect.bottom + spacing))
        self.roulette_rect = self.roulette_img.get_rect(midtop=(screen_width // 2, self.ttt_rect.bottom + spacing))
        self.dice_rect     = self.dice_img.get_rect(midtop=(screen_width // 2, self.roulette_rect.bottom + spacing))
        self.exchange_rect = self.exchange_img.get_rect(midtop=(screen_width // 2, self.dice_rect.bottom + spacing))

    def run(self):
        while True:
            screen.blit(self.background, (0, 0))

            screen.blit(self.slot_img,     self.slot_rect)
            screen.blit(self.ttt_img,      self.ttt_rect)
            screen.blit(self.roulette_img, self.roulette_rect)
            screen.blit(self.dice_img,     self.dice_rect)
            screen.blit(self.exchange_img, self.exchange_rect)

            # Rysujemy balans i nazwę bieżącego gracza (jeśli wybrano)
            if self.manager.current_player is not None:
                self.manager.current_player.draw(screen)
                name_surf = font_small.render(f"Gracz: {self.manager.current_player.name}", True, TEXT_COLOR)
                screen.blit(name_surf, (20, 20))

            # Instrukcja: P – zarządzanie graczami
            p_info = font_small.render("Naciśnij [P], aby zarządzać graczami", True, TEXT_COLOR)
            screen.blit(p_info, (20, screen_height - 40))

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT or (ev.type == pygame.KEYDOWN and ev.key == pygame.K_ESCAPE):
                    pygame.quit()
                    sys.exit()

                if ev.type == pygame.KEYDOWN and ev.key == pygame.K_p:
                    self.manager.set_screen(PlayerManagementScreen(self.manager))
                    return

                if ev.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = ev.pos

                    if self.slot_rect.collidepoint(mx, my):
                        self.manager.set_screen(SlotMachine(self.manager))
                        return

                    if self.ttt_rect.collidepoint(mx, my):
                        self.manager.set_screen(TicTacToe(self.manager))
                        return

                    if self.roulette_rect.collidepoint(mx, my):
                        self.manager.set_screen(Roulette(self.manager))
                        return

                    if self.dice_rect.collidepoint(mx, my):
                        self.manager.set_screen(DiceGame(self.manager))
                        return

                    if self.exchange_rect.collidepoint(mx, my):
                        self.manager.set_screen(ExchangeScreen(self.manager))
                        return

            pygame.display.flip()
            clock.tick(60)


class PlayerManagementScreen:
    def __init__(self, manager):
        self.manager = manager
        self.players = manager.players

        self.selected_index = None
        self.input_name = ""

        self.input_rect = pygame.Rect(
            screen_width // 2 - sw(300),
            sh(150),
            sw(680),
            sh(50)
        )
        self.add_rect = pygame.Rect(
            screen_width // 2 - sw(300),
            sh(220),
            sw(180),
            sh(50)
        )
        self.edit_rect = pygame.Rect(
            screen_width // 2 - sw(50),
            sh(220),
            sw(180),
            sh(50)
        )
        self.delete_rect = pygame.Rect(
            screen_width // 2 + sw(200),
            sh(220),
            sw(180),
            sh(50)
        )

        self.list_top = sh(300)
        self.list_height = sh(50)
        self.list_left = sw(100)
        self.list_width = sw(600)

        # Tło panelu graczy – używamy tego samego "kasyno.png"
        bg_img = os.path.join(base_path, "kasyno.png")
        self.bg_image = pygame.transform.smoothscale(
            pygame.image.load(bg_img).convert(), (screen_width, screen_height)
        )

    def draw(self):
        # Rysujemy tło
        screen.blit(self.bg_image, (0, 0))

        # Tytuł – teraz w kolorze TEXT_COLOR
        title = font_large.render("Zarządzanie graczami", True, TEXT_COLOR)
        screen.blit(title, (screen_width // 2 - title.get_width() // 2, sh(50)))

        # Pole tekstowe do wpisywania nazwy
        pygame.draw.rect(screen, (50, 50, 50), self.input_rect)
        prompt = self.input_name or "Wpisz imię/nick"
        txt_surf = font_med.render(prompt, True, TEXT_COLOR)
        screen.blit(txt_surf, (self.input_rect.x + 10, self.input_rect.y + 10))

        # Przycisk Dodaj – tekst wciąż czarny
        pygame.draw.rect(screen, (255, 215, 0), self.add_rect)
        add_txt = font_med.render("Dodaj", True, (0, 0, 0))
        screen.blit(add_txt, (
            self.add_rect.centerx - add_txt.get_width() // 2,
            self.add_rect.centery - add_txt.get_height() // 2
        ))

        # Przycisk Edytuj
        pygame.draw.rect(screen, (255, 215, 0), self.edit_rect)
        edit_txt = font_med.render("Edytuj", True, (0, 0, 0))
        screen.blit(edit_txt, (
            self.edit_rect.centerx - edit_txt.get_width() // 2,
            self.edit_rect.centery - edit_txt.get_height() // 2
        ))

        # Przycisk Usuń
        pygame.draw.rect(screen, (200, 50, 50), self.delete_rect)
        del_txt = font_med.render("Usuń", True, (0, 0, 0))
        screen.blit(del_txt, (
            self.delete_rect.centerx - del_txt.get_width() // 2,
            self.delete_rect.centery - del_txt.get_height() // 2
        ))

        # Lista graczy
        y = self.list_top
        for idx, gr in enumerate(self.players):
            entry_rect = pygame.Rect(self.list_left, y, self.list_width, self.list_height)
            if idx == self.selected_index:
                pygame.draw.rect(screen, (70, 70, 120), entry_rect)
            else:
                pygame.draw.rect(screen, (50, 50, 50), entry_rect)

            # Nazwa gracza w białym kolorze
            name_surface = font_med.render(gr.name, True, (255, 255, 255))
            screen.blit(name_surface, (
                entry_rect.x + 10,
                entry_rect.y + (self.list_height - name_surface.get_height()) // 2
            ))
            y += self.list_height + sh(5)

        # Instrukcja "Esc - powrót do menu" (w kolorze TEXT_COLOR)
        back_info = font_small.render("Esc - powrót do menu", True, TEXT_COLOR)
        screen.blit(back_info, (20, screen_height - 40))

    def run(self):
        while True:
            self.draw()

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        self.manager.set_screen(MainMenu(self.manager))
                        return
                    elif ev.key == pygame.K_BACKSPACE:
                        self.input_name = self.input_name[:-1]
                    else:
                        if len(self.input_name) < 20 and ev.unicode.isprintable():
                            self.input_name += ev.unicode

                if ev.type == pygame.MOUSEBUTTONDOWN:
                    mx, my = ev.pos

                    # Kliknięcie na liście graczy
                    y = self.list_top
                    for idx, gr in enumerate(self.players):
                        entry_rect = pygame.Rect(self.list_left, y, self.list_width, self.list_height)
                        if entry_rect.collidepoint(mx, my):
                            self.selected_index = idx
                            self.manager.current_player = self.players[idx]
                            break
                        y += self.list_height + sh(5)

                    # Kliknięcie "Dodaj"
                    if self.add_rect.collidepoint(mx, my):
                        if self.input_name.strip() != "":
                            existing_names = [g.name for g in self.players]
                            if self.input_name.strip() not in existing_names:
                                nowy = Gracz(self.input_name.strip())
                                self.players.append(nowy)
                                self.selected_index = len(self.players) - 1
                                self.manager.current_player = nowy
                                self.input_name = ""

                    # Kliknięcie "Edytuj"
                    if self.edit_rect.collidepoint(mx, my) and self.selected_index is not None:
                        if self.input_name.strip() != "":
                            self.players[self.selected_index].name = self.input_name.strip()
                            if (self.manager.current_player is not None
                                and self.manager.current_player == self.players[self.selected_index]):
                                self.manager.current_player.name = self.input_name.strip()
                            self.input_name = ""

                    # Kliknięcie "Usuń"
                    if self.delete_rect.collidepoint(mx, my) and self.selected_index is not None:
                        usuniety = self.players.pop(self.selected_index)
                        if self.manager.current_player == usuniety:
                            self.manager.current_player = None
                        self.selected_index = None
                        self.input_name = ""

            pygame.display.flip()
            clock.tick(60)


class DiceGame:
    def __init__(self, manager):
        self.manager = manager
        self.bet = ""
        self.player_guess = ""
        self.dice1 = None
        self.dice2 = None
        self.result = None
        self.is_rolling = False
        self.roll_start_time = 0
        self.roll_duration = 2.0
        self.current_roll1 = 0
        self.current_roll2 = 0
        self.message = ""
        self.input_bet = ""

        bg_path = os.path.join(base_path, "diceroll.png")
        self.background = pygame.transform.scale(
            pygame.image.load(bg_path).convert(), (screen_width, screen_height)
        )

        self.dice_imgs = []
        for i in range(1, 7):
            img_path = os.path.join(base_path, f"dice_{i}.png")
            surf = pygame.image.load(img_path).convert_alpha()
            self.dice_imgs.append(pygame.transform.scale(surf, (sw(250), sh(250))))

        self.dice_pos1 = (screen_width // 2 - sw(460), screen_height // 2 - sh(225))
        self.dice_pos2 = (screen_width // 2 + sw(60), screen_height // 2 - sh(225))

        self.input_rect     = pygame.Rect(screen_width//2 + sw(715), screen_height//2 - sh(267), sw(175), sh(50))
        self.bet_input_rect = pygame.Rect(screen_width // 2 + sw(715), screen_height - sh(630), sw(175), sh(50))

        spin_path = os.path.join(base_path, "spin.png")
        self.spin_img = pygame.transform.scale(pygame.image.load(spin_path).convert_alpha(), (sw(650), sh(225)))
        self.spin_rect = self.spin_img.get_rect(center=(screen_width//2 - sw(77), screen_height - sh(320)))

    def draw(self):
        screen.blit(self.background, (0, 0))
        # Rysujemy balans i nazwę bieżącego gracza
        if self.manager.current_player is not None:
            self.manager.current_player.draw(screen)
            name_surf = font_small.render(f"Gracz: {self.manager.current_player.name}", True, TEXT_COLOR)
            screen.blit(name_surf, (20, 20))

        # Podpowiedź do wpisania liczby
        guess_text = font_med.render(self.player_guess or "Podaj Liczbę 2-12", True, TEXT_COLOR)
        screen.blit(guess_text, self.input_rect)

        # Podpowiedź do wpisania stawki
        bet_text = font_med.render(self.input_bet or "Ile chcesz obstawić?", True, TEXT_COLOR)
        screen.blit(bet_text, self.bet_input_rect)

        if self.is_rolling:
            screen.blit(self.dice_imgs[self.current_roll1], self.dice_pos1)
            screen.blit(self.dice_imgs[self.current_roll2], self.dice_pos2)
        elif self.dice1 is not None and self.dice2 is not None:
            screen.blit(self.dice_imgs[self.dice1], self.dice_pos1)
            screen.blit(self.dice_imgs[self.dice2], self.dice_pos2)

        screen.blit(self.spin_img, self.spin_rect)

        # Komunikat wyniku
        if self.message:
            msg = font_med.render(self.message, True, (255, 255, 0))
            screen.blit(msg, msg.get_rect(center=(screen_width // 2, screen_height - sh(200))))

    def roll_dice(self):
        if self.manager.current_player is None:
            self.message = "Wybierz gracza przed grą!"
            return

        if not self.player_guess.isdigit():
            return

        guess = int(self.player_guess)
        if not (2 <= guess <= 12):
            self.message = "Liczba ma być z zakresu 2-12"
            return

        if not self.input_bet.isdigit() or not self.input_bet:
            self.message = ""
            return

        self.bet = int(self.input_bet)

        if self.manager.current_player.tokens < self.bet:
            self.message = "Za mało żetonów"
            return

        self.is_rolling = True
        self.roll_start_time = time()

        self.dice1 = random.randint(0, 5)
        self.dice2 = random.randint(0, 5)
        self.result = self.dice1 + self.dice2 + 2

    def update_animation(self):
        if not self.is_rolling:
            return

        current_time = time()
        elapsed = current_time - self.roll_start_time

        if elapsed >= self.roll_duration:
            self.is_rolling = False

            if self.result == int(self.player_guess):
                win_tokens = self.bet * 2
                self.manager.current_player.tokens += win_tokens
                if self.manager.current_player is not None:
                    save_balance_history(self.manager.current_player.name, "DiceGame", "zarobiono", int(win_tokens))
                self.message = f"Wygrałeś {win_tokens} żetonów!"
            else:
                self.manager.current_player.tokens -= self.bet
                if self.manager.current_player is not None:
                    save_balance_history(self.manager.current_player.name, "DiceGame", "wydano", int(self.bet))
                self.message = f"Przegrałeś {self.bet} żetonów."

        else:
            change_speed = max(0.05, 0.2 * (1 - elapsed / self.roll_duration))
            if random.random() < change_speed:
                self.current_roll1 = random.randint(0, 5)
                self.current_roll2 = random.randint(0, 5)

    def run(self):
        while True:
            self.update_animation()
            self.draw()

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        self.manager.set_screen(MainMenu(self.manager))
                        return
                    elif ev.key == pygame.K_BACKSPACE:
                        if self.bet_input_rect.collidepoint(pygame.mouse.get_pos()):
                            self.input_bet = self.input_bet[:-1]
                        else:
                            self.player_guess = self.player_guess[:-1]
                    elif ev.unicode.isdigit():
                        if self.bet_input_rect.collidepoint(pygame.mouse.get_pos()):
                            if len(self.input_bet) < 3:
                                self.input_bet += ev.unicode
                        elif len(self.player_guess) < 2:
                            self.player_guess += ev.unicode

                if ev.type == pygame.MOUSEBUTTONDOWN:
                    if self.spin_rect.collidepoint(ev.pos) and not self.is_rolling:
                        self.roll_dice()

            pygame.display.flip()
            clock.tick(60)

class TicTacToe:
    def __init__(self, manager):
        self.manager = manager
        self.board = [""] * 9
        self.player = "X"
        self.ai = "O"
        self.input_bet = ""
        self.winner = None
        self.message = ""
        self.end_time = None  # czas zakończenia gry

        bg = os.path.join(base_path, "kolkoikrzyzyk.png")
        self.bg = pygame.transform.smoothscale(
            pygame.image.load(bg).convert_alpha(), (screen_width, screen_height)
        )

        board_size = sw(850)
        self.board_size = board_size
        self.cell_size = board_size // 3

        self.ox = (screen_width - board_size) // 2 - 73
        self.oy = (screen_height - board_size) // 2

        self.cell_centers = []
        for row in range(3):
            for col in range(3):
                cx = self.ox + col * self.cell_size + self.cell_size // 2
                cy = self.oy + row * self.cell_size + self.cell_size // 2
                self.cell_centers.append((cx, cy))

        x_path = os.path.join(base_path, "x.png")
        o_path = os.path.join(base_path, "o.png")
        raw_x = pygame.image.load(x_path).convert_alpha()
        raw_o = pygame.image.load(o_path).convert_alpha()

        icon_size = int(self.cell_size * 0.8)
        self.x_img = pygame.transform.scale(raw_x, (icon_size, icon_size))
        self.o_img = pygame.transform.scale(raw_o, (icon_size, icon_size))

        self.bet_input_rect = pygame.Rect(screen_width - sw(245), screen_height // 2 - sh(35), sw(175), sh(50))

    def reset(self):
        self.board = [""] * 9
        self.winner = None
        self.input_bet = ""
        self.message = ""
        self.end_time = None

    def check_winner(self):
        wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
        for a, b, c in wins:
            if self.board[a] and self.board[a] == self.board[b] == self.board[c]:
                return self.board[a]
        if all(self.board):
            return "Draw"
        return None

    def ai_move(self):
        empties = [i for i, v in enumerate(self.board) if v == ""]
        if empties:
            self.board[random.choice(empties)] = self.ai

    def draw(self):
        screen.blit(self.bg, (0, 0))
        # Rysujemy balans i nazwę bieżącego gracza
        if self.manager.current_player is not None:
            self.manager.current_player.draw(screen)
            name_surf = font_small.render(f"Gracz: {self.manager.current_player.name}", True, TEXT_COLOR)
            screen.blit(name_surf, (20, 20))

        # Rysowanie planszy
        for idx, mark in enumerate(self.board):
            if not mark:
                continue
            cx, cy = self.cell_centers[idx]
            img = self.x_img if mark == "X" else self.o_img
            rect = img.get_rect(center=(cx, cy))
            screen.blit(img, rect)

        # Podpowiedź do wpisania stawki (TEXT_COLOR)
        bet_text = font_med.render(self.input_bet or "żetony", True, TEXT_COLOR)
        screen.blit(bet_text, bet_text.get_rect(center=self.bet_input_rect.center))

        # Wiadomość o wyniku
        if self.message:
            msg_surface = font_large.render(self.message, True, (255, 255, 0))
            screen.blit(msg_surface, msg_surface.get_rect(
                center=(screen_width // 2, screen_height - sh(75))))

    def run(self):
        while True:
            self.draw()

            current_time = pygame.time.get_ticks()
            if self.winner and self.end_time and current_time - self.end_time >= 2000:
                self.reset()

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        self.manager.set_screen(MainMenu(self.manager))
                        return
                    elif ev.key == pygame.K_BACKSPACE:
                        self.input_bet = self.input_bet[:-1]
                    elif ev.unicode.isdigit() and len(self.input_bet) < 3:
                        self.input_bet += ev.unicode

                if ev.type == pygame.MOUSEBUTTONDOWN and not self.winner:
                    mx, my = ev.pos

                    if (self.ox <= mx <= self.ox + self.board_size
                        and self.oy <= my <= self.oy + self.board_size):

                        if self.manager.current_player is None:
                            self.message = "Wybierz gracza!"
                            continue

                        if not self.input_bet.isdigit() or not self.input_bet:
                            continue

                        current_bet = int(self.input_bet)
                        if current_bet <= 0:
                            self.message = ""
                            continue
                        if self.manager.current_player.tokens < current_bet:
                            self.message = ""
                            continue

                        col = (mx - self.ox) // self.cell_size
                        row = (my - self.oy) // self.cell_size
                        idx = row * 3 + col

                        if self.board[idx] == "":
                            self.board[idx] = self.player
                            self.winner = self.check_winner()
                            if not self.winner:
                                self.ai_move()
                                self.winner = self.check_winner()

                            if self.winner:
                                if self.winner == self.player:
                                    wygrana = current_bet * 2
                                    self.manager.current_player.tokens += wygrana
                                    if self.manager.current_player is not None:
                                        save_balance_history(self.manager.current_player.name, "TicTacToe", "zarobiono", wygrana)
                                    self.message = f"Wygrałeś {wygrana} żetonów!"
                                elif self.winner == "Draw":
                                    self.message = "Remis."
                                else:
                                    self.manager.current_player.tokens -= current_bet
                                    if self.manager.current_player is not None:
                                        save_balance_history(self.manager.current_player.name, "TicTacToe", "wydano", current_bet)
                                    self.message = f"Przegrałeś {current_bet} żetonów."

                                self.end_time = pygame.time.get_ticks()

            pygame.display.flip()
            clock.tick(60)

class   SlotMachine:
    def __init__(self, manager):
        self.manager = manager
        self.bet_input = ""
        self.bet_amount = 10
        self.message = ""

        self.bet_input_rect = pygame.Rect(
            screen_width // 2 + sw(585),
            screen_height // 2 - sh(210),
            sw(175), sh(50)
        )

        self.positions = [(sw(350), sh(225)), (sw(725), sh(225)), (sw(1125), sh(225))]

        self.symbols = ["cherry.png", "lemon.png", "bell.png", "star.png", "diamond.png"]
        self.icons = []
        for sym in self.symbols:
            path = os.path.join(base_path, sym)
            img = pygame.image.load(path).convert_alpha()
            self.icons.append(pygame.transform.scale(img, (sw(300), sh(300))))

        bg_path = os.path.join(base_path, "slotmachine.png")
        self.bg = pygame.transform.scale(
            pygame.image.load(bg_path), (screen_width, screen_height)
        )

        spin_path = os.path.join(base_path, "spin.png")
        self.spin_img = pygame.transform.scale(pygame.image.load(spin_path).convert_alpha(), (sw(650), sh(225)))
        self.spin_rect = self.spin_img.get_rect(center=(screen_width // 2 - sw(75), screen_height - sh(250)))

        self.indices = [0, 0, 0]
        self.target_indices = [0, 0, 0]
        self.reel_offsets = [0, 0, 0]
        self.reel_speeds = [30, 30, 30]
        self.reel_done = [False, False, False]
        self.spinning = False
        self.spin_start = 0
        self.spin_dur = 1200

    def draw(self):
        screen.blit(self.bg, (0, 0))
        # Rysujemy balans i nazwę bieżącego gracza
        if self.manager.current_player is not None:
            self.manager.current_player.draw(screen)
            name_surf = font_small.render(f"Gracz: {self.manager.current_player.name}", True, TEXT_COLOR)
            screen.blit(name_surf, (20, 20))

        # Podpowiedź do wpisania stawki (TEXT_COLOR)
        bet_text = font_med.render(self.bet_input or "żetony", True, TEXT_COLOR)
        screen.blit(bet_text, bet_text.get_rect(center=(screen_width // 2 + sw(800), screen_height - sh(550))))

        window_height = sh(260)
        clip_rect = pygame.Rect(sw(250), sh(300), sw(1500), window_height)
        screen.set_clip(clip_rect)

        for i, idx in enumerate(self.indices):
            base_x, base_y = self.positions[i]
            offset = self.reel_offsets[i]
            next_idx = (idx + 1) % len(self.icons)

            if self.spinning and not self.reel_done[i]:
                draw_y = base_y - sh(50)
                screen.blit(self.icons[idx], (base_x, draw_y + offset))
                screen.blit(self.icons[next_idx], (base_x, draw_y + offset - sh(300)))
            else:
                centered_y = clip_rect.top + (window_height - sh(300)) // 2
                screen.blit(self.icons[idx], (base_x, centered_y))

        screen.set_clip(None)
        screen.blit(self.spin_img, self.spin_rect)

        if self.message:
            msg_surface = font_med.render(self.message, True, (255, 255, 0))
            screen.blit(msg_surface, msg_surface.get_rect(center=(screen_width // 2, screen_height - sh(116))))

    def start_spin(self):
        if self.manager.current_player is None:
            self.message = "Wybierz gracza przed grą!"
            return

        if not self.bet_input.isdigit():
            self.message = ""
            return

        amount = int(self.bet_input)
        if amount <= 0:
            self.message = ""
            return
        if amount > self.manager.current_player.tokens:
            self.message = ""
            return

        self.bet_amount = amount
        # Odejmujemy żetony dokładnie raz
        self.manager.current_player.tokens -= self.bet_amount

        self.target_indices = [random.randint(0, len(self.icons) - 1) for _ in range(3)]
        self.reel_offsets = [0, 0, 0]
        self.reel_done = [False, False, False]
        self.spinning = True
        self.spin_start = pygame.time.get_ticks()
        self.message = ""

    def update_spin(self):
        now = pygame.time.get_ticks()
        elapsed = now - self.spin_start

        for i in range(3):
            delay = i * 400
            if not self.reel_done[i]:
                if elapsed >= self.spin_dur + delay:
                    self.indices[i] = self.target_indices[i]
                    self.reel_offsets[i] = 0
                    self.reel_done[i] = True
                else:
                    self.reel_offsets[i] += self.reel_speeds[i]
                    if self.reel_offsets[i] >= sh(300):
                        self.reel_offsets[i] = 0
                        self.indices[i] = (self.indices[i] + 1) % len(self.icons)

        if all(self.reel_done):
            self.spinning = False
            if self.indices.count(self.indices[0]) == 3:
                win_tokens = self.bet_amount * 2
                self.manager.current_player.tokens += win_tokens
                if self.manager.current_player is not None:
                    save_balance_history(self.manager.current_player.name, "SlotMachine", "zarobiono", win_tokens)
                self.message = f"Wygrałeś {win_tokens} żetonów!"
            else:
                # Nie odejmujemy drugi raz – zostało odjęte w start_spin()
                if self.manager.current_player is not None:
                    save_balance_history(self.manager.current_player.name, "SlotMachine", "wydano", self.bet_amount)
                self.message = f"Przegrałeś {self.bet_amount} żetonów."
                self.bet_input = ""

    def run(self):
        while True:
            self.draw()

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        self.manager.set_screen(MainMenu(self.manager))
                        return
                    elif ev.key == pygame.K_BACKSPACE:
                        self.bet_input = self.bet_input[:-1]
                    elif ev.unicode.isdigit() and len(self.bet_input) < 3:
                        self.bet_input += ev.unicode
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    if self.spin_rect.collidepoint(ev.pos):
                        self.start_spin()

            if self.spinning:
                self.update_spin()

            pygame.display.flip()
            clock.tick(60)

class Roulette:
    def __init__(self, manager):
        self.manager = manager
        self.bet_input = ""
        self.bet_amount = 0
        self.message = ""

        self.bet_input_rect = pygame.Rect(
            screen_width // 2 - sw(150),
            screen_height - sh(250),
            sw(300), sh(50)
        )

        self.selected = None
        self.color_selected = False
        self.is_spinning = False
        self.spin_start = 0
        self.spin_dur = 3000
        self.wheel_angle = 0
        self.start_angle = 0
        self.spin_target_angle = 0
        self.final_num = None

        self.wheel_numbers = [
            0, 32, 15, 19, 4, 21, 2, 25, 17, 34, 6, 27, 13, 36, 11, 30, 8, 23, 10, 5, 24, 16, 33, 1,
            20, 14, 31, 9, 22, 5, 18, 29, 7, 28, 12, 35, 3, 26
        ]

        bg_path = os.path.join(base_path, "ruletkaback.png")
        self.bg = pygame.transform.smoothscale(
            pygame.image.load(bg_path).convert(), (screen_width, screen_height)
        )

        wheel_path = os.path.join(base_path, "wheel.png")
        raw = pygame.image.load(wheel_path).convert_alpha()
        size = int(min(screen_width, screen_height) * 0.8)
        self.wheel_img = pygame.transform.smoothscale(raw, (size, size))
        self.wheel_rect = self.wheel_img.get_rect(center=(screen_width // 2, screen_height // 2 - sh(40)))

        spin_path = os.path.join(base_path, "spin.png")
        self.spin_img = pygame.transform.scale(pygame.image.load(spin_path), (sw(300), sh(100)))
        self.spin_rect = self.spin_img.get_rect(center=(screen_width // 2, screen_height - sh(75)))

        self.color_imgs = {
            "red": pygame.transform.scale(
                pygame.image.load(os.path.join(base_path, "red.png")).convert_alpha(),
                (sw(300), sh(100))
            ),
            "black": pygame.transform.scale(
                pygame.image.load(os.path.join(base_path, "black.png")).convert_alpha(),
                (sw(300), sh(100))
            ),
            "green": pygame.transform.scale(
                pygame.image.load(os.path.join(base_path, "green.png")).convert_alpha(),
                (sw(300), sh(100))
            )
        }

        left_x = sw(30)
        start_y = screen_height // 2 - sh(150)
        self.color_rects = {
            "red": pygame.Rect(left_x, start_y, sw(300), sh(100)),
            "black": pygame.Rect(left_x, start_y + sh(120), sw(300), sh(100)),
            "green": pygame.Rect(left_x, start_y + sh(240), sw(300), sh(100)),
        }

        self.red_numbers = {
            15, 4, 2, 17, 6, 13, 11, 8, 10, 24, 33, 20, 31, 22, 18, 7, 12, 3
        }

    def draw(self):
        screen.blit(self.bg, (0, 0))
        # Rysujemy balans i nazwę bieżącego gracza
        if self.manager.current_player is not None:
            self.manager.current_player.draw(screen)
            name_surf = font_small.render(f"Gracz: {self.manager.current_player.name}", True, TEXT_COLOR)
            screen.blit(name_surf, (20, 20))

        # Podpowiedź do wpisania stawki (TEXT_COLOR)
        bet_text = font_med.render(self.bet_input or "żetony", True, TEXT_COLOR)
        screen.blit(bet_text, bet_text.get_rect(center=(screen_width // 2 + sw(800), screen_height - sh(550))))

        try:
            amt = int(self.bet_input)
            if self.manager.current_player and amt > self.manager.current_player.tokens:
                err = font_small.render("Za mało żetonów!", True, (255, 50, 50))
                screen.blit(err, (self.bet_input_rect.x, self.bet_input_rect.y - sh(30)))
        except (ValueError, TypeError):
            pass

        if self.is_spinning:
            elapsed = pygame.time.get_ticks() - self.spin_start
            t = min(elapsed / self.spin_dur, 1.0)
            t = 1 - (1 - t) ** 3
            self.wheel_angle = (self.start_angle + t * self.spin_target_angle) % 360
            rotated_img = pygame.transform.rotate(self.wheel_img, self.wheel_angle)
            screen.blit(rotated_img, rotated_img.get_rect(center=self.wheel_rect.center))
            if elapsed >= self.spin_dur:
                self.is_spinning = False
                self.resolve()
        else:
            rotated_img = pygame.transform.rotate(self.wheel_img, self.wheel_angle)
            screen.blit(rotated_img, rotated_img.get_rect(center=self.wheel_rect.center))

        if self.final_num is not None and not self.is_spinning:
            txt = font_large.render(str(self.final_num), True, (255, 0, 0))
            screen.blit(txt, txt.get_rect(center=self.wheel_rect.center))

        for name, rect in self.color_rects.items():
            screen.blit(self.color_imgs[name], rect)

        screen.blit(self.spin_img, self.spin_rect)

        if self.message:
            msg = font_med.render(self.message, True, (255, 255, 0))
            screen.blit(msg, msg.get_rect(center=(screen_width // 2, screen_height - sh(140))))

    def resolve(self):
        num = self.final_num
        color = "green" if num == 0 else ("red" if num in self.red_numbers else "black")

        if self.selected == color:
            win_tokens = self.bet_amount * 2
            self.manager.current_player.tokens += win_tokens
            self.message = f"Wygrano {win_tokens} żetonów!"
            if self.manager.current_player is not None:
                save_balance_history(self.manager.current_player.name, "Roulette", "zarobiono", win_tokens)

        elif self.selected is not None:
            # Żetony zostały już odjęte w momencie start_spin()
            if self.manager.current_player is not None:
                save_balance_history(self.manager.current_player.name, "Roulette", "wydano", self.bet_amount)
            self.message = f"Przegrano {self.bet_amount} żetonów."

        self.selected = None
        self.color_selected = False
        self.final_num = None
        self.bet_input = ""

    def run(self):
        while True:
            self.draw()

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        self.manager.set_screen(MainMenu(self.manager))
                        return
                    elif ev.unicode.isdigit() and len(self.bet_input) < 3:
                        self.bet_input += ev.unicode
                    elif ev.key == pygame.K_BACKSPACE:
                        self.bet_input = self.bet_input[:-1]

                if ev.type == pygame.MOUSEBUTTONDOWN:
                    x, y = ev.pos

                    for name, rect in self.color_rects.items():
                        if rect.collidepoint(x, y):
                            self.selected = name
                            self.color_selected = True

                    if self.spin_rect.collidepoint(x, y) and self.color_selected:
                        if self.manager.current_player is None:
                            self.message = "Wybierz gracza!"
                            continue

                        if not self.bet_input.isdigit() or not self.bet_input:
                            self.message = "Podaj poprawną liczbę żetonów."
                            continue
                        amount = int(self.bet_input)
                        if amount < 1:
                            self.message = "Minimalna stawka to 10 żetonów."
                            continue
                        if amount > self.manager.current_player.tokens:
                            self.message = "Za mało żetonów."
                            continue

                        self.message = ""
                        self.bet_amount = amount
                        # Odejmujemy żetony raz
                        self.manager.current_player.tokens -= self.bet_amount
                        self.is_spinning = True
                        self.spin_start = pygame.time.get_ticks()
                        self.final_num = random.choice(self.wheel_numbers)

                        idx = self.wheel_numbers.index(self.final_num)
                        angle_per_number = 360 / len(self.wheel_numbers)
                        final_angle = idx * angle_per_number
                        self.spin_target_angle = (360 * 5) + (360 - final_angle)
                        self.start_angle = self.wheel_angle

            pygame.display.flip()
            clock.tick(60)

class ExchangeScreen:
    def __init__(self, manager):
        self.manager = manager
        self.input_text = ""
        self.message = ""

        token_bg_path = os.path.join(base_path, "tokenexchange.png")
        self.bg1 = pygame.transform.scale(pygame.image.load(token_bg_path).convert_alpha(), (screen_width, screen_height))
        money_bg_path = os.path.join(base_path, "moneyexchange.png")
        self.bg2 = pygame.transform.scale(pygame.image.load(money_bg_path).convert_alpha(), (screen_width, screen_height))
        self.bg = self.bg1

        spin_path = os.path.join(base_path, "tokenexchangebutton.png")
        self.btn = pygame.transform.scale(pygame.image.load(spin_path).convert_alpha(), (sw(1025), sh(200)))
        self.btn_rect = self.btn.get_rect(center=(sw(870), sh(780)))

        swap_path = os.path.join(base_path, "swap.png")
        self.swap_img = pygame.transform.scale(pygame.image.load(swap_path).convert_alpha(), (sw(300), sh(300)))
        self.swap_rect = self.swap_img.get_rect(center=(screen_width - 125, 200))

    def draw(self):
        screen.blit(self.bg, (0, 0))
        # Rysujemy balans i nazwę bieżącego gracza
        if self.manager.current_player is not None:
            self.manager.current_player.draw(screen)
            name_surf = font_small.render(f"Gracz: {self.manager.current_player.name}", True, TEXT_COLOR)
            screen.blit(name_surf, (20, 20))

        if self.manager.current_player is not None:
            bal_x, bal_y = self.manager.current_player.balance_pos
            money_text = font_med.render(f"{int(self.manager.current_player.money)}", True, TEXT_COLOR)
            screen.blit(money_text, (bal_x + self.manager.current_player.money_offset[0], bal_y + self.manager.current_player.money_offset[1]))
            tokens_text = font_med.render(f"{self.manager.current_player.tokens}", True, TEXT_COLOR)
            screen.blit(tokens_text, (bal_x + self.manager.current_player.tokens_offset[0], bal_y + self.manager.current_player.tokens_offset[1]))

        input_box = pygame.Rect(screen_width // 2 - sw(577), screen_height // 2 - sh(200), sw(1025), sh(250))
        text_surface = font_huge.render(self.input_text or "żetony", True, TEXT_COLOR)
        text_rect = text_surface.get_rect(center=(input_box.centerx, input_box.centery - sh(20)))
        screen.blit(text_surface, text_rect)

        screen.blit(self.btn, self.btn_rect)
        screen.blit(self.swap_img, self.swap_rect)

        if self.message:
            msg = font_med.render(self.message, True, (255, 255, 0))
            screen.blit(msg, msg.get_rect(center=(screen_width // 2, screen_height - sh(140))))

    def swap_mode(self):
        if self.bg == self.bg1:
            self.bg = self.bg2
        else:
            self.bg = self.bg1

    def exchange_tokens(self):
        if self.manager.current_player is None:
            self.message = "Wybierz gracza!"
            return

        if not self.input_text.isdigit():
            self.message = "Podaj liczbę!"
            return

        amount = int(self.input_text)
        if amount < 120:
            self.message = "Minimalna kwota to 120 zł."
            return
        if amount > self.manager.current_player.money:
            self.message = "Za mało pieniędzy."
            return

        tokens_gained = amount // 120
        cost = tokens_gained * 120

        self.manager.current_player.money -= cost
        self.manager.current_player.tokens += tokens_gained
        self.input_text = ""
        self.message = f"Wymieniono {cost} zł na {tokens_gained} żetonów"

        save_balance_history_exchange(
            self.manager.current_player.name,
            "TokenExchange",
            tokens_gained,
            -cost
        )

    def exchange_money(self):
        if self.manager.current_player is None:
            self.message = "Wybierz gracza!"
            return

        if not self.input_text.isdigit():
            self.message = "Podaj liczbę żetonów!"
            return

        amount = int(self.input_text)
        if amount <= 0:
            self.message = "Minimalna liczba żetonów to 1"
            return
        if amount > self.manager.current_player.tokens:
            self.message = "Za mało żetonów."
            return

        money_gained = amount * 120
        self.manager.current_player.tokens -= amount
        self.manager.current_player.money += money_gained
        self.input_text = ""
        self.message = f"Wymieniono {amount} żetonów na {money_gained} zł"

        save_balance_history_exchange(
            self.manager.current_player.name,
            "TokenExchange",
            -amount,
            money_gained
        )

    def run(self):
        while True:
            self.draw()

            for ev in pygame.event.get():
                if ev.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                if ev.type == pygame.KEYDOWN:
                    if ev.key == pygame.K_ESCAPE:
                        self.manager.set_screen(MainMenu(self.manager))
                        return
                    elif ev.key == pygame.K_BACKSPACE:
                        self.input_text = self.input_text[:-1]
                    elif ev.unicode.isdigit() and len(self.input_text) < 8:
                        self.input_text += ev.unicode
                if ev.type == pygame.MOUSEBUTTONDOWN:
                    x, y = ev.pos
                    if self.swap_rect.collidepoint(x, y):
                        self.swap_mode()
                    if self.btn_rect.collidepoint(x, y):
                        if self.bg == self.bg1:
                            self.exchange_tokens()
                        else:
                            self.exchange_money()

            pygame.display.flip()
            clock.tick(60)


class GameManager:
    def __init__(self):
        self.players = []            # lista obiektów Gracz
        self.current_player = None   # zaznaczony Gracz
        self.current = MainMenu(self)

    def set_screen(self, screen_obj):
        self.current = screen_obj

    def run(self):
        while True:
            self.current.run()
            pygame.display.flip()
            clock.tick(60)



GameManager().run()
