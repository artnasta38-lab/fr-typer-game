import pygame
import sys
import json
import random
import csv
import time

pygame.init()

base_width = 1100
base_height = 650
width = base_width
height = base_height

def resize_screen(scale):
    global font, font_2, font_3, font_4, azerty_font, results_font
    font = pygame.font.Font("LobsterTwo-Bold.ttf", int(60 * scale))
    font_2 = pygame.font.Font('Lora-MediumItalic.ttf', int(45 * scale))
    font_3 = pygame.font.Font('Lora-MediumItalic.ttf', int(35 * scale))
    font_4 = pygame.font.Font("LobsterTwo-Bold.ttf", int(52 * scale))
    azerty_font = pygame.font.Font('Lora-MediumItalic.ttf', int(25 * scale))
    results_font = pygame.font.Font('Lora-MediumItalic.ttf', int(15 * scale))


main_color_light = (220, 234, 240)
main_color_dark = (0, 56, 65)
text_color = (255,255,255)
correct_color = (3, 161, 142)
error_color = (255, 99, 71)

button_color = (252, 252, 238)
hover_color = (255, 200, 120)
sc = pygame.display.set_mode((width, height), pygame.RESIZABLE)
pygame.display.set_caption("FR-Typer Тренажер французского")
pygame.display.set_icon(pygame.image.load("bddeaa7d949134975bac43d2d13fd64d.jpg"))
clock = pygame.time.Clock()
FPS = 60

font = pygame.font.Font("LobsterTwo-Bold.ttf", 60)
font_2 = pygame.font.Font('Lora-MediumItalic.ttf', 45)
font_3 = pygame.font.Font('Lora-MediumItalic.ttf', 35)
font_4 = pygame.font.Font("LobsterTwo-Bold.ttf", 52)
azerty_font = pygame.font.Font('Lora-MediumItalic.ttf', 25)
results_font = pygame.font.Font('Lora-MediumItalic.ttf', 15)
openpage_img = pygame.image.load('openpage.jpg')
scaled_image = pygame.transform.scale(pygame.image.load('main-menu.png'), (400, 400))
results_button = pygame.image.load('results-buttons.png')
light_theme = pygame.image.load('theme.png')
current_screen = 'start'
mouse_over_letter = -1

def load_language(lang_code):
    with open(f'languages/lang_{lang_code}.json', 'r', encoding='utf-8') as file:
        return json.load(file)
mapping = {}
def load_words(filename):
    global mapping
    with open(f"words/fr_{filename}.json", "r", encoding="utf-8") as f:
        file = json.load(f)["entries"]
    if modes[mode_index] == lang['AZERTY prompts']:
        with open("words/fr_accents_codes.json", "r", encoding="utf-8") as map_f:
            mapping = json.load(map_f)["mapping"]
    return file

def get_mode_and_pack(mode, pack):
    words_packs = ['a1_common', 'university_words', 'stress_words']
    phrases_packs = ['a2_daily', 'university_phrases']

    if mode == lang['words']:
        if pack == lang['University']:
            return words_packs[1]
        return words_packs[0]

    elif mode == lang['A2-B1 phrases']:
        if pack == lang['University']:
            return phrases_packs[-1]
        return phrases_packs[0]

    elif mode == lang['AZERTY prompts']:
        if pack == lang['University']:
            return 'university_words'
        elif pack == lang['Common words']:
            return 'a1_common'
        elif pack == lang['Common phrases']:
            return 'a2_daily'
    elif mode == lang['stress']:
        return words_packs[-1]


current_language = 'ru'
lang = load_language(current_language)
mode_index = 0
duration_index = 0
changed_mode = False
changed_index = False
changed_pack = False
pack_index = 0

class Button():
    def __init__(self, width, height, x, y, text ='', sound = None, font = None, color = button_color, font_color = (215,125,49)):
        self.text = text
        self.width = width
        self.height = height
        self.x = x
        self.y = y
        self.sound = sound
        if sound:
            self.sound = pygame.mixer.Sound(sound)
        self.is_hovered = False
        self.font = font if font else pygame.font.Font(None, 60)
        self.color = color
        self.font_color = font_color
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)
    def draw(self, sc, outline = None):
        color = hover_color if self.is_hovered else self.color
        pygame.draw.rect(sc, color, self.rect, 0, border_radius=30)
        if outline:
            pygame.draw.rect(sc, outline,(self.x-2, self.y-2, self.width + 4, self.height + 4), 0)
        if self.text != '':
            text = self.font.render(self.text, True, self.font_color)
            text_rect = text.get_rect(center=self.rect.center)
            sc.blit(text, text_rect)

class ImageButton(Button):
    def __init__(self, width, height, x, y, image1, image2, text='', sound=None, font=None, font_color=(215, 125, 49)):
        self.image1 = pygame.image.load(image1).convert_alpha()
        self.image1 = pygame.transform.scale(self.image1, (width, height))
        self.image2 = pygame.image.load(image2).convert_alpha()
        self.image2 = pygame.transform.scale(self.image2, (width, height))
        self.rect = pygame.Rect(x, y, width, height)
        self.current_image = self.image1
        super().__init__(width, height, x, y, text, sound, font, font_color)
    def draw(self, sc):
        sc.blit(self.current_image, self.rect)
    def pressed(self,event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                if self.current_image == self.image1:
                    self.current_image = self.image2
                else:
                    self.current_image = self.image1
                return True
        return False


game_active = False
pause_menu = False
game_prestart = True
input_text = ""
all_words = []
session_pack = []
typed_chars = 0
correct_chars = 0
total_words = 0
typed_words = 0
time_left = 60
wpm = 0
accuracy = 100
progress_data = []

def get_current_mode_and_pack():
    mode_label = modes[mode_index]
    pack_label = packs[pack_index]
    return f"{mode_label} | {pack_label}"

def start_game():
    global game_active, session_pack,  input_text, all_words, pack_names, total_words, time_left
    global typed_chars, correct_chars, game_prestart, typed_words, progress_data, timer

    game_active = True
    input_text = ""
    game_prestart = True

    mode = modes[mode_index]
    pack = packs[pack_index]
    json_file = get_mode_and_pack(mode, pack)
    all_words = load_words(json_file)
    shuffled = all_words[:]
    random.shuffle(shuffled)
    session_pack = shuffled[:15]

    total_words = 0
    time_left = [30, 60, 120][duration_index]
    timer = time.time()
    typed_chars = 0
    correct_chars = 0
    typed_words = 0
    progress_data = []
def processing_input(event):
    global input_text, session_pack, total_words, all_words, typed_chars, correct_chars, typed_words
    if not session_pack:
        return
    current_word = session_pack[0]

    if event.key == pygame.K_BACKSPACE:
        if input_text:
            input_text = input_text[:-1]
            typed_chars -= 1

    elif event.key == pygame.K_RETURN:
        input_text = ''
        typed_words -= 1
        session_pack.pop(0)
        if all_words:
            session_pack.append(random.choice(all_words))
    elif event.key == pygame.K_SPACE:
        if len(input_text) < len(current_word):
            input_text += ' '
        else:
            typed_words += len(input_text.strip().split())
            input_text = ''
            session_pack.pop(0)
            if all_words:
                session_pack.append(random.choice(all_words))

    else:
        mods = pygame.key.get_mods()
        is_altgr = bool(mods & pygame.KMOD_RALT)

        char = event.unicode
        if not(char and char != ' ' and len(char)==1):
            return
        if is_altgr:
            altgr_mapping = {
                'e': 'é',
                'a': 'à',
                'c': 'ç',
                'u': 'ù',
                '6': 'ê',
                '[': 'è',
                'o': 'œ',
                '6': 'ô',
                'i': 'î'
            }
            char = altgr_mapping.get(char.lower(), char)
        input_text += char
        typed_chars += 1
        input_pos = len(input_text) - 1
        if input_pos < len(current_word) and char.lower() == current_word[input_pos].lower():
            correct_chars += 1



button1 = Button(250, 80, 430, 500, lang['play'], "click.wav")
button2 = Button(410, 80, 50, 50, lang['modes'], "click.wav", font_2, (215,125,49 ), button_color)
button3 = Button(300, 80, 720, 400, lang['russian'], "click.wav", font_3)
button4 = Button(300, 80, 720, 500, lang['french'], "click.wav", font_3)
button5 = Button(250,80, 150, 540, lang['Back'], "click.wav", font_3)
button6 = Button(410,80,50,160,lang['duration'],"click.wav",font_2, (215,125,49), button_color)
button7 = Button(410,100, 50, 400, lang['start'], "click.wav", font_2)
button8 = Button(410, 80, 50, 270, lang['packs'], "click.wav", font_2, (215,125,49), button_color)
image1 = ImageButton(100, 100, 20, 530, 'theme.png', 'darktheme.png')
image2 = ImageButton(100, 100, 20, 530, 'darktheme.png', 'theme.png')
button_pause = Button(300, 80, 400, 285, lang['start game'], "click.wav", font_3)
back_to_menu = Button(270, 80, 770, 540, lang['back to menu'], "click.wav", font_3)
button_continue = Button(300, 80, 400, 285, lang['continue'], "click.wav", font_3)
png = Button(200, 60, 80, 450, lang['save png'], "click.wav", results_font)
export_csv = Button(200, 60, 380, 450, lang['export csv'], "click.wav", results_font)
copy = Button(200, 60, 680, 450, lang['copy'], "click.wav", results_font)


Running = True
modes = [lang['words'],lang['A2-B1 phrases'], lang['stress'], lang['AZERTY prompts']]
duration = [lang['30 seconds'], lang['60 seconds'], lang['120 seconds']]
packs = [lang['Common words'], lang['Common phrases'], lang['University']]

while Running:
    mouse = pygame.mouse.get_pos()
    button1.is_hovered = button1.rect.collidepoint(mouse)
    button2.is_hovered = button2.rect.collidepoint(mouse)
    button3.is_hovered = button3.rect.collidepoint(mouse)
    button4.is_hovered = button4.rect.collidepoint(mouse)
    button5.is_hovered = button5.rect.collidepoint(mouse)
    button6.is_hovered = button6.rect.collidepoint(mouse)
    button7.is_hovered = button7.rect.collidepoint(mouse)
    button8.is_hovered = button8.rect.collidepoint(mouse)
    image1.is_hovered = image1.rect.collidepoint(mouse)
    button_pause.is_hovered = button_pause.rect.collidepoint(mouse)
    back_to_menu.is_hovered = back_to_menu.rect.collidepoint(mouse)
    button_continue.is_hovered = button_continue.rect.collidepoint(mouse)
    png.is_hovered = png.rect.collidepoint(mouse)
    export_csv.is_hovered = export_csv.rect.collidepoint(mouse)
    copy.is_hovered = copy.rect.collidepoint(mouse)


    if current_screen in ['game_light', 'game_dark']:
        mouse_x, mouse_y = mouse
        if 80 <= mouse_x <= 600 and 100 <= mouse_y <= 160:
            x_pos = 80
            mouse_over_letter = -1

            current_word = session_pack[0] if session_pack else ""
            for i, char in enumerate(current_word):
                surface = font_4.render(char, True, text_color)
                char_rect = pygame.Rect(x_pos, 100, surface.get_width(), 60)

                if char_rect.collidepoint(mouse_x, mouse_y):
                    mouse_over_letter = i
                    break

                x_pos += surface.get_width()
        else:
            mouse_over_letter = -1

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            Running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button in (4, 5):
            if current_screen in ('game_light', 'game_dark'):
                continue
        if event.type == pygame.MOUSEBUTTONDOWN:
            if button1.is_hovered:
                if button1.sound:
                    button1.sound.play()
                current_screen = 'menu_light'
                image1.current_image = image1.image1

            if button2.rect.collidepoint(mouse):
                if button2.sound:
                    button2.sound.play()
                mode_index = (mode_index + 1) % len(modes)
                button2.text = modes[mode_index]
                changed_mode = True

            if button3.rect.collidepoint(mouse):
                if button3.sound:
                    button3.sound.play()
                lang = load_language('ru')
                button1.text = lang['play']
                button2.text = lang['modes']
                button3.text = lang['russian']
                button4.text = lang['french']
                button5.text = lang['Back']
                button6.text = lang['duration']
                button7.text = lang['start']
                button_pause.text = lang['start game']
                back_to_menu.text = lang['back to menu']
                button_continue.text = lang['continue']
                png.text = lang['save png']
                copy.text = lang['copy']
                export_csv.text = lang['export csv']
                modes = [lang['words'], lang['A2-B1 phrases'], lang['stress'], lang['AZERTY prompts']]
                duration = [lang['30 seconds'], lang['60 seconds'], lang['120 seconds']]
                if not changed_mode:
                    button2.text = lang['modes']
                else:
                    button2.text = modes[mode_index]
                if not changed_index:
                    button6.text = lang['duration']
                else:
                    button6.text = duration[duration_index]
                packs = [lang['Common words'], lang['Common phrases'], lang['University']]
                if not changed_pack:
                    button8.text = lang['packs']
                else:
                    button8.text = packs[pack_index]

            if button4.rect.collidepoint(mouse):
                if button4.sound:
                    button4.sound.play()
                lang = load_language('fr')
                button1.text = lang['play']
                button2.text = lang['modes']
                button3.text = lang['russian']
                button4.text = lang['french']
                button5.text = lang['Back']
                button6.text = lang['duration']
                button7.text = lang['start']
                button_pause.text = lang['start game']
                back_to_menu.text = lang['back to menu']
                button_continue.text = lang['continue']
                png.text = lang['save png']
                copy.text = lang['copy']
                export_csv.text = lang['export csv']
                modes = [lang['words'], lang['A2-B1 phrases'], lang['stress'], lang['AZERTY prompts']]
                duration = [lang['30 seconds'], lang['60 seconds'], lang['120 seconds']]
                if not changed_mode:
                    button2.text = lang['modes']
                else:
                    button2.text = modes[mode_index]
                if not changed_index:
                    button6.text = lang['duration']
                else:
                    button6.text = duration[duration_index]
                packs = [lang['Common words'], lang['Common phrases'], lang['University']]
                if not changed_pack:
                    button8.text = lang['packs']
                else:
                    button8.text = packs[pack_index]

            if button5.rect.collidepoint(mouse):
                if button5.sound:
                    button5.sound.play()
                current_screen = 'start'

            if button6.rect.collidepoint(mouse):
                if button6.sound:
                    button6.sound.play()
                duration_index = (duration_index + 1) % len(duration)
                button6.text = duration[duration_index]
                changed_index = True

            if button7.rect.collidepoint(mouse):
                if button7.sound:
                    button7.sound.play()
                if image1.current_image == image1.image1:
                    current_screen = 'game_light'
                else:
                    current_screen = 'game_dark'
                start_game()
            if button8.rect.collidepoint(mouse):
                if button8.sound:
                    button8.sound.play()
                pack_index = (pack_index + 1) % len(packs)
                button8.text = packs[pack_index]
                changed_pack = True

            if button_pause.rect.collidepoint(mouse) and (pause_menu or game_prestart):
                if button_pause.sound:
                    button_pause.sound.play()
                if game_prestart:
                    game_prestart = False
                pause_menu = False

            if button_continue.rect.collidepoint(mouse) and pause_menu:
                if button_continue.sound:
                    button_continue.sound.play()
                pause_menu = False

            if back_to_menu.rect.collidepoint(mouse):
                if back_to_menu.sound:
                      back_to_menu.sound.play()
                game_active = False
                pause_menu = False
                game_prestart = True
                input_text = ""
                session_pack = []
                current_screen = 'menu_light' if image1.current_image == image1.image1 else 'menu_dark'

            if current_screen == 'results':
                if png.rect.collidepoint(mouse):
                    pygame.image.save(sc, f"results_{int(time.time())}.png")
                    print('Png файл сохранён!')
                elif export_csv.rect.collidepoint(mouse):
                    with open(f"results_{int(time.time())}.csv", 'w', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        writer.writerow(['WPM', wpm])
                        writer.writerow(['Accuracy', accuracy])
                        writer.writerow(['Time', [30,60,120][duration_index]])
                    print(lang['done export'])
                elif copy.rect.collidepoint(mouse):
                    try:
                        pygame.scrap.init()
                        text = f"WPM: {wpm:.1f}, Accuracy: {accuracy:.1f}%"
                        pygame.scrap.put(pygame.SCRAP_TEXT, text.encode('utf-8'))
                        print("Результат скопирован!")
                    except:
                        print("Копирование недоступно")

        if image1.pressed(event):
            if image1.current_image == image1.image1:
                current_screen = 'menu_light'
            else:
                current_screen = 'menu_dark'

        if event.type == pygame.KEYDOWN:
            if game_active and not pause_menu:
                if event.key == pygame.K_ESCAPE:
                    pause_menu = True
                else:
                    processing_input(event)
            elif pause_menu and event.key == pygame.K_ESCAPE:
                pause_menu = False
        if event.type == pygame.VIDEORESIZE:
            width, height = event.w, event.h
            sc = pygame.display.set_mode((width, height), pygame.RESIZABLE)
            scale = min(width / base_width, height / base_height)
            resize_screen(scale)
    img_ratio = openpage_img.get_width() / openpage_img.get_height()
    screen_ratio = width / height
    if screen_ratio > img_ratio:
        new_height = height
        new_width = int(height * img_ratio)
    else:
        new_width = width
        new_height = int(width / img_ratio)
    stretched = pygame.transform.smoothscale(openpage_img, (new_width, new_height))
    img_x = (width - new_width) // 2
    img_y = (height - new_height) // 2

    if current_screen == 'start':
        sc.fill((255,255,255))
        sc.blit(stretched, (img_x, img_y))
        text = font.render('Vitesse de frappe au clavier', True, text_color)
        text_rect = text.get_rect(center=(width // 2, height //4))
        sc.blit(text, text_rect)
        button1.draw(sc)
    elif current_screen == 'menu_light':
        sc.fill(main_color_light)
        button2.draw(sc)
        button3.draw(sc)
        button4.draw(sc)
        sc.blit(scaled_image, (620, 0))
        button5.draw(sc)
        image1.draw(sc)
        button6.draw(sc)
        button8.draw(sc)
        button7.draw(sc)
    elif current_screen == 'menu_dark':
        sc.fill(main_color_dark)
        button2.draw(sc)
        button3.draw(sc)
        button4.draw(sc)
        sc.blit(scaled_image, (620, 0))
        button5.draw(sc)
        image2.draw(sc)
        button6.draw(sc)
        button8.draw(sc)
        button7.draw(sc)
    elif current_screen == 'game_light':
        sc.fill(main_color_light)
        pygame.draw.rect(sc, hover_color, (480, 220, 580, 90), border_radius=15)
        pygame.draw.rect(sc, (255, 255, 255), (480, 220, 580, 90), 3, border_radius=15)
        text = font_4.render(input_text, True, (255, 255, 255))
        sc.blit(text, (490, 220))

        x = 80
        current_word = session_pack[0]

        for i, char in enumerate(current_word):
            if i < len(input_text):
                input_char = input_text[i]
                color = correct_color if input_char.lower() == char.lower() else error_color
            else:
                color = text_color

            surface = font_4.render(char, True, color)
            sc.blit(surface, (x, 100))
            if modes[mode_index] == lang['AZERTY prompts'] and char in mapping and i == mouse_over_letter:
                hint = azerty_font.render(mapping[char], True, hover_color)
                sc.blit(hint, (x, 150))

            x += surface.get_width()

        words_list = session_pack[:15]

        for i, word in enumerate(words_list[1:15]):
            w = font_3.render(word, True, (100, 100, 100))
            sc.blit(w, (80, 180 + i * 30))

        if game_active and not pause_menu and not game_prestart:
            elapsed_time = time.time() - timer
            if elapsed_time >= 1.0:
                time_left -= 1
                timer = time.time()
            elapsed_seconds = [30, 60, 120][duration_index] - time_left
            if elapsed_seconds > 0:
                wpm = (typed_chars / 5.0) * (60.0 / elapsed_seconds)
            else:
                wpm = 0
            progress_data.append(typed_chars)
            if time_left == 0:
                game_active = False
                current_screen ='results'

        if typed_chars > 0:
            accuracy = min(100, int(correct_chars / typed_chars * 100))
        else:
            accuracy = 100

        hud_rect = pygame.Rect(680, 70, 400, 80)
        pygame.draw.rect(sc, text_color, hud_rect, border_radius=25)

        circle_center = (hud_rect.centerx, hud_rect.centery)
        circle_radius = 40
        pygame.draw.circle(sc, text_color, circle_center, circle_radius)
        pygame.draw.circle(sc, (164, 232,237), circle_center, circle_radius, 5)

        pygame.draw.rect(sc, (164, 232,237 ), hud_rect, 5, border_radius=25)

        stats_font = pygame.font.Font('Lora-MediumItalic.ttf', 28)
        timer_text = stats_font.render('{}'.format(time_left), True, (0,0,0))
        typed_words_text = stats_font.render(f"{int(typed_words)} words", True, (0,0,0))
        wpm_text = stats_font.render(f"WPM: {int(wpm)}", True, (0, 0, 0))
        acc_text = stats_font.render(f"{accuracy}%", True, (0,0,0))
        mode_pack_text = get_current_mode_and_pack()
        mode_text = stats_font.render(mode_pack_text, True, (0,0,0))

        sc.blit(timer_text, (710, 70))
        sc.blit(typed_words_text, (960, 110))
        sc.blit(wpm_text, (960, 70))
        sc.blit(acc_text, (710, 110))
        sc.blit(mode_text, (650, 30))

        if pause_menu or game_prestart:
            pop_up_window = pygame.Surface((base_width, base_height))
            pop_up_window.set_alpha(100)
            pop_up_window.fill((255,255,255))
            sc.blit(pop_up_window, (0,0))

            menu_rect = pygame.Rect(270, 120, 600, 400)
            pygame.draw.rect(sc, main_color_light, menu_rect, border_radius=15)
            back_to_menu.draw(sc)
            if game_prestart:
                button_pause.rect.center = (width // 2, height // 2 - 80)
                button_pause.draw(sc)

            if pause_menu:
                button_continue.rect.center = (width // 2, height // 2 - 80)
                button_continue.draw(sc)
                y_offset = 320
                pause_font = pygame.font.Font('Lora-MediumItalic.ttf', 30)

                mode_text = pause_font.render(f"{lang['modes']}:{modes[mode_index]}", True, text_color)
                sc.blit(mode_text, (width // 2 - 200, y_offset))

                pack_text = pause_font.render(f"{lang['packs']}: {packs[pack_index]}", True, text_color)
                sc.blit(pack_text, (width // 2 - 200, y_offset + 30))

                time_text = pause_font.render(f"{lang['time']}: {int(time_left)}с", True, text_color)
                sc.blit(time_text, (width // 2 - 200, y_offset + 60))

                theme_text = pause_font.render(lang['dark theme'] if 'dark' in current_screen else lang['light theme'], True, text_color)
                sc.blit(theme_text, (width // 2 - 200, y_offset + 90))

    elif current_screen == 'game_dark':
        sc.fill(main_color_dark)
        pygame.draw.rect(sc, (65, 66, 76), (480, 220, 580, 90))
        pygame.draw.rect(sc, button_color, (480, 220, 580, 90), 4, border_radius=15)
        text = font_4.render(input_text, True, text_color)
        sc.blit(text, (490, 220))

        x = 80
        current_word = session_pack[0]
        for i, char in enumerate(current_word):
            if i < len(input_text):
                input_char = input_text[i]
                color = correct_color if input_char.lower() == char.lower() else error_color
            else:
                color = text_color

            surface = font_4.render(char, True, color)
            sc.blit(surface, (x, 100))
            if modes[mode_index] == lang['AZERTY prompts'] and char in mapping and i == mouse_over_letter:
                hint = azerty_font.render(mapping[char], True, button_color)
                sc.blit(hint, (x, 150))
            x += surface.get_width()

        words_list = session_pack[:15]

        for i, word in enumerate(words_list[1:15]):
            w = font_3.render(word, True, (180, 180, 180))
            sc.blit(w, (80, 180 + i*30))

        if game_active and not pause_menu and not game_prestart:
            elapsed_time = time.time() - timer
            if elapsed_time >= 1.0:
                time_left -= 1
                timer = time.time()

            elapsed_seconds = [30, 60, 120][duration_index] - time_left
            if elapsed_seconds > 0:
                wpm = (typed_chars / 5.0) * (60.0 / elapsed_seconds)
            else:
                wpm = 0

            progress_data.append(typed_chars)
            if time_left == 0:
                game_active = False
                current_screen = 'results'

        if typed_chars > 0:
               accuracy = min(100, int(correct_chars / typed_chars * 100))
        else:
               accuracy = 100

        hud_rect = pygame.Rect(680, 70, 400, 80)
        pygame.draw.rect(sc, (40, 40, 40, 220), hud_rect, border_radius=25)

        circle_center = (hud_rect.centerx, hud_rect.centery)
        circle_radius = 40
        pygame.draw.circle(sc, (60, 60, 60), circle_center, circle_radius)
        pygame.draw.circle(sc, (4,133,126), circle_center, circle_radius, 5)

        pygame.draw.rect(sc, (4, 133, 126), hud_rect, 5, border_radius=25)

        stats_font = pygame.font.Font('Lora-MediumItalic.ttf', 28)
        timer_text = stats_font.render(f"{int(time_left)}s", True, (255, 255, 255))
        wpm_text = stats_font.render(f"WPM: {int(wpm)}", True, (255, 255, 255))
        typed_words_text = stats_font.render(f"{int(typed_words)} words", True, (255, 255, 255))
        acc_text = stats_font.render(f"{accuracy}%", True, (255, 255, 255))
        mode_pack_text = get_current_mode_and_pack()
        mode_text = stats_font.render(mode_pack_text, True, (255, 255, 255))

        sc.blit(timer_text, (710, 70))
        sc.blit(typed_words_text, (960, 110))
        sc.blit(wpm_text, (960, 70))
        sc.blit(acc_text, (710, 110))
        sc.blit(mode_text, (650, 30))

        if pause_menu or game_prestart:
            pop_up_window = pygame.Surface((base_width, base_height))
            pop_up_window.set_alpha(100)
            pop_up_window.fill((255,255,255))
            sc.blit(pop_up_window, (0,0))
            back_to_menu.draw(sc)
            menu_rect = pygame.Rect(270, 120, 600, 400)
            pygame.draw.rect(sc, main_color_dark, menu_rect, border_radius=15)

            if game_prestart:
                button_pause.rect.center = (width // 2, height // 2 - 80)
                button_pause.draw(sc)

        if pause_menu:
            button_continue.rect.center = (width // 2, height // 2 - 80)
            button_continue.draw(sc)
            y_offset = 320
            pause_font = pygame.font.Font('Lora-MediumItalic.ttf', 30)

            mode_text = pause_font.render(f"{lang['modes']}:{modes[mode_index]}", True, text_color)
            sc.blit(mode_text, (width // 2 - 200, y_offset))

            pack_text = pause_font.render(f"{lang['packs']}: {packs[pack_index]}", True, text_color)
            sc.blit(pack_text, (width // 2 - 200, y_offset + 30))

            time_text = pause_font.render(f"{lang['time']}: {int(time_left)}с", True, text_color)
            sc.blit(time_text, (width // 2 - 200, y_offset + 60))

            theme_text = pause_font.render(lang['dark theme'] if 'dark' in current_screen else lang['light theme'], True,text_color)
            sc.blit(theme_text, (width // 2 - 200, y_offset + 90))
    elif current_screen == 'results':
        sc.fill((118,186,181))
        text1 = font.render(lang['results'], True, button_color)
        sc.blit(text1, (50, 30))
        window_with_results = pygame.Surface((800, 500))
        window_with_results.set_alpha(100)
        window_with_results.fill(text_color)
        sc.blit(window_with_results, (150,75))
        pygame.draw.rect(sc, (255, 255, 255), (200, 160, 510, 150), 3)
        if len(progress_data) > 10:
            for i in range(len(progress_data) - 1):
                x1 = 200 + i * 500 // len(progress_data)
                y1 = 300 - progress_data[i] * 140 // max(progress_data)
                x2 = 200 + (i + 1) * 500 // len(progress_data)
                y2 = 300 - progress_data[i + 1] * 140 // max(progress_data)
                pygame.draw.line(sc, correct_color, (x1, y1), (x2, y2), 4)


        sc.blit(wpm_text, (200,110))
        sc.blit(acc_text, (500, 110))
        results_screen = pygame.image.load('results-menu.png')
        results_button = pygame.transform.scale(pygame.image.load('results-buttons.png'), (250, 200))
        resized = pygame.transform.scale(results_screen, (400,400))
        sc.blit(resized, (700, 200))
        sc.blit(results_button, (120, 300))
        sc.blit(results_button, (320, 300))
        sc.blit(results_button, (520, 300))
        back_to_menu.draw(sc)
        png.draw(sc)
        export_csv.draw(sc)
        copy.draw(sc)

    pygame.display.flip()
    clock.tick(FPS)
pygame.quit()
sys.exit()

