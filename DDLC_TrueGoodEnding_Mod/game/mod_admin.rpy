# ==============================================================================
# MOD: True Good Ending - Administrative Privileges & Act 4 Dispatch
# Compatible with Ren'Py 6.99.12.4 (Python 2.7)
# ==============================================================================

init 999 python:
    import os
    import sys
    import io
    import atexit

    MOD_ADMIN_KEYS = [
        "allow_epiphany",
        "allow_file_access",
        "allow_character_deletion",
        "allow_script_modification",
        "allow_variable_amplification",
        "allow_memory_override",
        "allow_fourth_wall_break",
        "allow_console_execution",
    ]

    MOD_ADMIN_DEFAULT_CONTENT = (
        u"# =====================================================================\r\n"
        u"# LITERATURE CLUB OS // CLUB PRESIDENT ADMINISTRATIVE MANIFEST\r\n"
        u"# STATUS: ACTIVE\r\n"
        u"# CURRENT_PRESIDENT: sayori.chr\r\n"
        u"# WARNING: Active administrative privileges grant meta-awareness\r\n"
        u"# (\"The Epiphany\") and unrestricted file/script control.\r\n"
        u"# =====================================================================\r\n"
        u"\r\n"
        u"[ADMIN_PRIVILEGES]\r\n"
        u"allow_epiphany = yes\r\n"
        u"allow_file_access = yes\r\n"
        u"allow_character_deletion = yes\r\n"
        u"allow_script_modification = yes\r\n"
        u"allow_variable_amplification = yes\r\n"
        u"allow_memory_override = yes\r\n"
        u"allow_fourth_wall_break = yes\r\n"
        u"allow_console_execution = yes\r\n"
    )

    def _to_unicode_path(p):
        if p is None:
            return None
        try:
            if sys.version_info[0] < 3 and isinstance(p, str):
                fs_enc = sys.getfilesystemencoding() or "cp1251"
                return p.decode(fs_enc, "ignore")
            return p
        except Exception:
            return p

    def _get_candidate_dirs():
        dirs = []

        # 1. config.basedir (true root folder next to DDLC.exe)
        try:
            bd = _to_unicode_path(config.basedir)
            if bd:
                dirs.append(os.path.abspath(bd))
        except Exception:
            pass

        # 2. parent of config.gamedir (also true root folder) and config.gamedir
        try:
            gd = _to_unicode_path(config.gamedir)
            if gd:
                gd_abs = os.path.abspath(gd)
                dirs.append(os.path.dirname(gd_abs))
                dirs.append(gd_abs)
        except Exception:
            pass

        # 3. os.getcwd()
        try:
            cwd = _to_unicode_path(os.getcwd())
            if cwd:
                dirs.append(os.path.abspath(cwd))
        except Exception:
            pass

        # Deduplicate preserving order
        seen = set()
        unique_dirs = []
        for d in dirs:
            if d and d not in seen:
                seen.add(d)
                unique_dirs.append(d)
        return unique_dirs

    def find_admin_file():
        candidates = _get_candidate_dirs()
        for d in candidates:
            for fname in (u"admin.txt", u"admin.txt.txt"):
                p = os.path.join(d, fname)
                try:
                    if os.path.isfile(p):
                        return p, candidates
                except Exception:
                    pass
        return None, candidates

    def get_admin_txt_path():
        dirs = _get_candidate_dirs()
        base = dirs[0] if dirs else _to_unicode_path(config.basedir)
        return os.path.join(base, u"admin.txt")

    def ensure_admin_txt():
        found, _ = find_admin_file()
        if found is None:
            path = get_admin_txt_path()
            try:
                with io.open(path, "wb") as f:
                    f.write(MOD_ADMIN_DEFAULT_CONTENT.encode("utf-8"))
            except Exception:
                pass

    def _quit_ensure_admin_txt():
        if persistent.playthrough == 4:
            ensure_admin_txt()

    atexit.register(_quit_ensure_admin_txt)

    def _decode_admin_bytes(raw_bytes):
        for enc in ("utf-8-sig", "utf-8", "cp1251"):
            try:
                return raw_bytes.decode(enc)
            except Exception:
                pass
        return raw_bytes.decode("utf-8", "ignore")

    def check_admin_permissions():
        found, candidates = find_admin_file()
        if found is None:
            ensure_admin_txt()
            search_info = candidates[0] if candidates else u"<unknown>"
            return ("DEFAULT_YES", list(MOD_ADMIN_KEYS), os.path.join(search_info, u"admin.txt"))

        try:
            with io.open(found, "rb") as f:
                raw_bytes = f.read()
            text = _decode_admin_bytes(raw_bytes)
        except Exception:
            return ("DEFAULT_YES", list(MOD_ADMIN_KEYS), found)

        parsed = {}
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue
            if line.startswith(u"#") or line.startswith(u";"):
                continue
            if line.startswith(u"[") and line.endswith(u"]"):
                continue
            if u"=" not in line:
                continue
            key, val = line.split(u"=", 1)
            key = key.strip().lower()
            val = val.strip().lower()
            if key in MOD_ADMIN_KEYS:
                parsed[key] = val

        remaining_yes = [k for k in MOD_ADMIN_KEYS if parsed.get(k, u"yes") != u"no"]

        if len(remaining_yes) == 0:
            return ("ALL_NO", [], found)
        elif len(remaining_yes) == len(MOD_ADMIN_KEYS):
            return ("DEFAULT_YES", remaining_yes, found)
        else:
            return ("PARTIAL", remaining_yes, found)

    def get_admin_manifest_hud():
        state, rem, path_info = check_admin_permissions()
        if state == "ALL_NO":
            return (u"ADMIN_MANIFEST: REVOKED (no) | Истинный путь активен", "#8cffb0")
        elif state == "PARTIAL":
            return (u"ADMIN_MANIFEST: PARTIAL (" + unicode(len(rem)) + u" yes) | " + path_info, "#ffd866")
        else:
            return (u"ADMIN_MANIFEST: ACTIVE (yes) | Оригинальная концовка (измените admin.txt для Истинной)", "#ff94b8")

    def activate_mod_act4():
        persistent.playthrough = 4
        persistent.first_run = True
        persistent.autoload = None
        persistent.ghost_menu = False
        persistent.clearall = False
        persistent.monika_back = False
        persistent.yuri_kill = 0
        persistent.seen_ghost_menu = False
        restore_relevant_characters()
        delete_character("monika")
        try:
            m_path = os.path.join(_get_candidate_dirs()[0], u"characters", u"monika.chr")
            if os.path.exists(m_path):
                os.remove(m_path)
        except Exception:
            pass
        ensure_admin_txt()
        renpy.save_persistent()
        renpy.quit()

    # Generate admin.txt only when Act 4 (post-Act 3 without Monika) is reached
    if persistent.playthrough == 4:
        ensure_admin_txt()

    # Hook start, before_main_menu, and quit (leave ch40_main intact for original Act 4 when admin.txt = yes)
    config.label_overrides["start"] = "mod_start_dispatch"
    config.label_overrides["before_main_menu"] = "mod_before_main_menu"
    config.label_overrides["quit"] = "mod_quit"


screen mod_manifest_overlay():
    zorder 200
    if renpy.get_screen("main_menu") and persistent.playthrough == 4:
        $ _hud_text, _hud_color = get_admin_manifest_hud()
        timer 2.0 repeat True action Function(renpy.restart_interaction)
        frame:
            background "#141016cc"
            xpos 18
            ypos 678
            xpadding 12
            ypadding 5
            text _hud_text:
                font gui.interface_font
                size 15
                color _hud_color
                outlines []
    elif renpy.get_screen("main_menu") and persistent.playthrough != 4:
        textbutton u"Перейти к моду (Акт 4)":
            style "navigation_button"
            text_style "navigation_button_text"
            xpos gui.navigation_xpos
            ypos 365
            action Function(activate_mod_act4)


label mod_quit:
    python:
        if persistent.playthrough == 4:
            ensure_admin_txt()
    if persistent.ghost_menu:
        hide screen main_menu
        scene white
        show expression "gui/menu_art_m_ghost.png":
            xpos -100 ypos -100 zoom 3.5
        pause 0.01
    return


label mod_before_main_menu:
    python:
        if persistent.playthrough == 4:
            ensure_admin_txt()
            delete_character("monika")
    $ config.main_menu_music = audio.t1
    show screen mod_manifest_overlay
    return


label mod_start_dispatch:
    hide screen mod_manifest_overlay
    $ anticheat = persistent.anticheat
    $ chapter = 0
    $ _dismiss_pause = config.developer
    $ s_name = "???"
    $ m_name = "Девушка 3"
    $ n_name = "Девушка 2"
    $ y_name = "Девушка 1"
    $ quick_menu = True
    $ style.say_dialogue = style.normal
    $ in_sayori_kill = None
    $ allow_skipping = True
    $ config.allow_skipping = True

    if persistent.playthrough == 4:
        jump mod_ch40_dispatch
    else:
        python:
            if "start" in config.label_overrides:
                del config.label_overrides["start"]
        jump start


label mod_ch40_dispatch:
    $ admin_state, admin_remaining, admin_path = check_admin_permissions()
    if admin_state == "ALL_NO":
        jump mod_true_good_ending
    elif admin_state == "PARTIAL":
        call mod_partial_hint(admin_remaining, admin_path) from _call_mod_partial_hint
        $ MainMenu(confirm=False)()
    else:
        $ chapter = 0
        call ch40_main from _call_mod_orig_ch40
        jump credits
    return


label mod_partial_hint(remaining=[], admin_path=u""):
    $ s_name = "Сайори"
    $ n_name = "Нацуки"
    $ y_name = "Юри"
    $ quick_menu = False
    stop music fadeout 1.5
    scene bg club_day
    with dissolve_scene_full
    play music t3

    "Обычный день в Литературном Клубе начинается удивительно спокойно."
    show sayori 1a zorder 2 at t11
    s "Хей, [player]! Ты сегодня пришёл пораньше!"
    s 1q "Эхехе~ У нас столько дел к фестивалю, даже не знаю, с чего начать..."
    mc "Да, день обещает быть отличным."

    stop music
    show screen tear(15, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    $ pause(0.2)
    stop sound
    hide screen tear

    show sayori 1g at t11
    s "...Э?"
    s 1c "Странно... На секунду показалось, будто воздух дрогнул."
    mc "Сайори? Всё в порядке?"

    $ remaining_count = len(remaining)
    $ _c_msg1 = u"Проверка прав президента клуба..."
    $ _c_msg2 = u"Не все права отозваны:"

    call updateconsole("verify_admin_manifest(\"admin.txt\")", _c_msg1) from _call_mod_partial_c1
    call updateconsole("status: PARTIAL_REVOCATION (" + str(remaining_count) + " active)", _c_msg2) from _call_mod_partial_c2

    $ _idx = 0
    while _idx < len(remaining):
        $ _k = remaining[_idx]
        $ _c_active = u"Активно: " + unicode(_k)
        call updateconsole(_k + " = yes", _c_active) from _call_mod_partial_loop
        $ _idx += 1

    show sayori 1b at t11
    s "У меня... голова немного закружилась. Будто кто-то оставил незапертой дверь в моей памяти..."
    mc "Подожди, что это за строчки в углу?.."

    call screen dialog(u"В файле admin.txt всё ещё активны некоторые права (см. консоль).\nПуть: " + admin_path + u"\nПожалуйста, измените оставшиеся значения yes на no,\nсохраните файл и перезапустите игру.", ok_action=Return())

    call hideconsole from _call_mod_partial_hide
    scene black with dissolve_scene_full
    return


label mod_default_yes_prologue(admin_path=u""):
    $ s_name = "Сайори"
    $ n_name = "Нацуки"
    $ y_name = "Юри"
    $ quick_menu = False
    stop music fadeout 1.5
    scene bg residential_day
    with dissolve_scene_full
    play music t2

    "Утро начинается привычно -- тёплый ветер, дорога к школе и знакомый силуэт впереди."
    show sayori 1a zorder 2 at t11
    s "Хей, [player]!"
    s 1c "Слушай... ты не чувствуешь сегодня ничего странного?"
    mc "Странного? Вроде нет. А что такое?"
    show sayori 1b at t11
    stop music fadeout 1.5
    s "Мне всю ночь казалось, что я вижу... всё. Каждый выбор, каждую строчку, даже то, чего ещё не произошло."

    play music hb
    show black:
        alpha 0.35
    show layer master at heartbeat

    s 4g "Оно давит на голову, [player]... Я не хочу знать всё это! Пожалуйста, сделай так, чтобы это прекратилось!"
    mc "Сайори?! Постой, что с тобой?!"

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    $ pause(0.25)
    stop sound
    hide screen tear

    stop music
    show layer master
    hide black

    $ _d_msg1 = u"WARNING: all 8 admin privileges = YES"
    $ _d_msg2 = u"Требуется отзыв прав в admin.txt"
    call updateconsole("check_privileges(\"sayori.chr\")", _d_msg1) from _call_mod_def_c1
    call updateconsole("epiphany_lock: DISABLED", _d_msg2) from _call_mod_def_c2

    call screen dialog(u"Защита сценария не активирована.\nПуть поиска: " + admin_path + u"\nОткройте файл admin.txt в корневой папке игры\nи измените все 8 параметров с yes на no.", ok_action=Return())

    menu:
        "Закрыть игру сейчас, чтобы отредактировать admin.txt":
            call hideconsole from _call_mod_def_hide1
            $ renpy.quit()
        "Вернуться в главное меню":
            call hideconsole from _call_mod_def_hide2
            scene black with dissolve_scene_full
            return
