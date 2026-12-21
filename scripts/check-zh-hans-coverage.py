#!/usr/bin/env python3
"""Screenshot-based localization regression checks for Vitrine-owned UI.

This does not establish visual correctness; it catches missing exact translations,
untranslated custom render paths and accidental changes to raw selection identifiers.
"""
from __future__ import annotations

import ast
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "tweak" / "Sources"
TRANSLATIONS = json.loads((ROOT / "localization" / "zh-Hans.json").read_text(encoding="utf-8"))
# Exact literal keys seen in screenshots from follow-up batches 1-3, plus repeat failures.
CASES = {
    # Follow-up 4: dynamic Karaoke model alert, spatial voice note/value, and generated translation errors.
    "Shared/Sing/Sing.x": [
        "Karaoke needs its voice model, which is downloaded from Mod Settings",
        "Karaoke needs iOS 18, the first its voice model runs on",
    ],
    "Shared/Sing/SingSettings.m": [
        "After %.0f s",
        "How far ahead the voice sings, and how much of the room you hear",
        "The singer's voice keeps its place",
        "Update paused · %@ of %@", "Paused · %@ of %@",
        "%@%@%@ from Hugging Face.",
        "The last try failed: %@\n\n",
        "The new voice model runs on the Neural Engine",
        "\n\nKaraoke is tested on the iPhone 15 Pro. On iPhones older than the iPhone 12 it may not keep up, even with the light model.",
        "\n\nKaraoke is tested on the iPhone 15 Pro. On iPhones older than the iPhone 12 it may not keep up; the light model has a better chance.",
        "The download waits for Wi-Fi. Over cellular",
        "What has come in is kept",
        "The voice model coming in stops",
        "Remove the other model?",
        "%@ is not in use. Removing it frees",
    ],
    "Redesigned/Lyrics/SGRSingButton.m": [
        "Karaoke turns the vocals down with a voice model",
        "\n\nThe last try failed: %@",
    ],
    "Redesigned/Lyrics/SGRKaraokeView.m": [
        "Apple Intelligence could not translate the song (%@).",
        "Apple's Translate could not translate the song (%@).",
    ],
    "Redesigned/Home/HomeSettings.m": [
        "Top picks, the tinted shortcut pills",
        "A shelf Home does not show today",
    ],
    "Redesigned/Home/HomeTopPicks.x": ["Home's first shelf above"],
    "Redesigned/Player/PlayerSettings.m": ["Brightness above 100%"],
    "Redesigned/NowPlayingBar/NowPlayingBarSettings.m": [
        "Kept on the bar between the tabs", "On the full now playing bar",
    ],
    "Redesigned/Navbar/NavbarSettings.m": ["Drag a tab to move it. Tap one", "Drag a tab to move it. Tap a tab", "With Custom tab bar off, the bar shows"],
    "Redesigned/Album/AlbumSettings.m": [
        "At the top of an album", "The artist under a track",
        "Any other section Spotify sends", "Sections are told apart",
    ],
    "Shared/Sing/SGSpatialPreview.m": [
        "Motion & Fitness is off", "Following your head. Turn it",
        "Following your head. Turn Spatial", "Preview. With AirPods",
    ],
    "Shared/HeadGestures/HeadGesturesSettings.m": [
        "Nod twice or shake your head to control the music",
        "They work while Spotify plays through headphones",
    ],
    "Shared/Haptics/SGVibrationsPreview.m": [
        "Tap to feel Controls", "Tap to feel Music Haptics",
        "In the Background is played", "Turn on Controls or Music",
    ],
    "Shared/Flags/FlagPages.m": ["One minute option", "Options sheet is always on"],
    "Shared/AudioEffects/AudioEffectsPage.m": [
        "Crossfeed is %@ by Boris Mikhaylov. Liveprog runs on %@, from Cockos' WDL.",
    ],
    "Shared/AudioEffects/AudioEffectsPresetsPage.m": [
        "Corrections that make your headphones", "With this on, the correction",
    ],
    "Shared/ListeningStats/ListeningStatsPage.m": [
        "In Spotify's account privacy settings",
    ],
    "Shared/LiveActivity/LiveActivitySettings.m": [
        "Colors: Spotify puts the cover",
        "How long the sound fades before a sleep timer",
    ],
}
# A former bug silently overwrote earlier screenshot checks by repeating a dict key.
# Inspect this Python source's own literal so duplicate CASES groups always fail CI.
case_nodes = [
    node.value for node in ast.parse(Path(__file__).read_text(encoding="utf-8")).body
    if isinstance(node, ast.Assign)
    and any(isinstance(target, ast.Name) and target.id == "CASES" for target in node.targets)
]
assert len(case_nodes) == 1 and isinstance(case_nodes[0], ast.Dict), "CASES must be one literal dictionary"
case_keys = [key.value for key in case_nodes[0].keys if isinstance(key, ast.Constant)]
assert len(case_keys) == len(set(case_keys)), "Duplicate screenshot regression group: previous checks would be lost"

STRINGS = re.compile(r'@"(?:\\.|[^"\\])*"(?:\s*@?"(?:\\.|[^"\\])*")*')
PIECES = re.compile(r'"(?:\\.|[^"\\])*"')


def extract_strings(file: Path) -> list[str]:
    content = file.read_text(encoding="utf-8")
    found = []
    for m in STRINGS.finditer(content):
        try:
            found.append("".join(json.loads(x) for x in PIECES.findall(m.group())))
        except ValueError:
            continue  # non-JSON Objective-C escapes not used by screenshots
    return found


checked = 0
for rel, prefixes in CASES.items():
    strings = extract_strings(SRC / rel)
    for prefix in prefixes:
        candidates = [text for text in strings if text.startswith(prefix)]
        assert len(candidates) == 1, (rel, prefix, len(candidates))
        key = candidates[0]
        assert key in TRANSLATIONS, ("Untranslated screenshot string", rel, key)
        assert TRANSLATIONS[key] != key, ("No-op translation", rel, key)
        checked += 1

def contains(path: str, needle: str) -> bool:
    return needle in (SRC / path).read_text(encoding="utf-8")

# Exact matching is necessary, but insufficient: verify the custom renderers translate.
assert contains("Settings/SGModPage.m", "row.subtitleTranslated ? row.subtitle : SGL(row.subtitle)")
assert contains("Settings/SGPageStyle.m", "label.text = SGL(text);")
assert contains("Shared/Sing/SGSpatialPreview.m", "text = SGT(text);")
assert contains('Shared/Haptics/SGVibrationsPreview.m', '_caption.text = captionFor(_feature)') and contains('Shared/Haptics/SGVibrationsPreview.m', 'return SGL(@"Tap to feel Controls")')
assert contains('Shared/AudioEffects/AudioEffectsPage.m', 'stringWithFormat:SGL(@"Crossfeed is %@ by Boris Mikhaylov.')
assert contains('Shared/AudioEffects/AudioEffectsPage.m', 'initWithString:line attributes:grey')
assert contains("Redesigned/Lyrics/SGRKaraokeView.m", "shownError = [NSString stringWithFormat:SGT(@\"Apple Intelligence left ")
# Mod-owned picker display; raw system font names/Spotify Encore selectors remain unchanged.
assert contains("Shared/Fonts/FontImport.m", "SGZHFontDisplayName(title)")
assert contains("Shared/Fonts/FontImport.m", "setObject:_families[(NSUInteger)path.row] forKey:SGKeyAppFontFamily")
assert contains("Shared/Navigation/AddTabSheet.m", "SGZHIconDisplayName(name, symbols)")
assert contains("Shared/Navigation/AddTabSheet.m", "_draft.icon = _sections[(NSUInteger)path.section][(NSUInteger)path.row]")
assert contains("Shared/AudioEffects/AudioEffectsPresetsPage.m", "SGZHAutoEqCatalogDisplayName(headphone.name)")
assert contains("Shared/AudioEffects/AudioEffectsPresetsPage.m", "SGFillCell(cell, output[@\"name\"]")
assert contains("Shared/AudioEffects/AudioEffectsPresetsPage.m", "SGAutoEqOutputName()")
assert contains("Shared/AudioEffects/AudioEffectsPresetsPage.m", "_applying = headphone.path")
assert contains('Shared/AudioEffects/AudioEffectsPresetsPage.m', 'if (builtIn || [name isEqualToString:SGDSPBeforePresets]) name = SGL(name);')
assert contains("Shared/AudioEffects/AudioEffectsPresetsPage.m", "SGDSPLoadBuiltInPreset(path.row)")

# Follow-up 4: test real render entrypoints, not just dictionary presence.
assert contains("Shared/Sing/Sing.x", 'stringWithFormat:SGT(@"Karaoke needs its voice model')
assert contains("Shared/Sing/SGSingCard.m", "NSString *words = SGT(SGSingStatusText());")
assert contains("Shared/Sing/SGSingCard.m", 'alertControllerWithTitle:SGL(@"Karaoke") message:SGT(detail)')
assert contains("Shared/Sing/SGSingCard.m", 'actionWithTitle:SGL(SGSingCurrentState()')
assert contains("Shared/Sing/SingSettings.m", 'stringWithFormat:SGL(@"After %.0f s")')
assert contains("Redesigned/Lyrics/SGRSingButton.m", 'message:SGT(message)')
assert contains("Redesigned/Lyrics/SGRKaraokeView.m", "message:alertMessage")
assert contains("Redesigned/Lyrics/SGRKaraokeView.m", "[NSString stringWithFormat:SGT(format), translated]")
assert contains("Shared/LyricsTranslation/OnDeviceTranslation.swift", 'Apple Intelligence could not translate the song (')
assert contains("Redesigned/Lyrics/SGRKaraokeView.m", "NSString *translated = SGT(reason);")
example = TRANSLATIONS["Apple Intelligence could not translate the song (%@)."].replace(
    "%@", TRANSLATIONS["The model refused to answer."])
assert example == "Apple 智能无法翻译这首歌曲（模型拒绝提供译文）。", example
assert TRANSLATIONS["After %.0f s"] == "%.0f 秒后"
assert "恢复正前方" in TRANSLATIONS[next(k for k in TRANSLATIONS if k.startswith("How far ahead the voice sings"))]

# Latest Karaoke model-download screenshot: each dynamic template must be localized
# BEFORE NSString's format inserts the varying model size or error explanation.
sing_settings = (SRC / "Shared/Sing/SingSettings.m").read_text(encoding="utf-8")
assert 'stringWithFormat:SGL(@"%@%@%@ from Hugging Face.' in sing_settings
assert 'stringWithFormat:SGL(@"The last try failed: %@\\n\\n")' in sing_settings
assert 'update ? SGL(@"The new voice model runs on the Neural Engine' in sing_settings
assert 'stringByAppendingString:SGL(SGSingChosenModel() == SGSingModelLight' in sing_settings
assert 'stringWithFormat:SGL(@"The download waits for Wi-Fi.' in sing_settings
assert 'stringWithFormat:SGL(@"%@ is not in use. Removing it frees %@' in sing_settings
assert 'stringWithFormat:SGL(update ? @"Update paused · %@ of %@" : @"Paused · %@ of %@")' in sing_settings
assert 'SGSingDownloadModel()' in sing_settings and 'SGSingDeleteOtherModel()' in sing_settings
# Every substantial English source string in this Mod page must have a catalog
# entry, regardless of whether it is currently visible in a particular screenshot.
uncatalogued = [
    value for value in extract_strings(SRC / "Shared/Sing/SingSettings.m")
    if len(value) >= 12 and " " in value and value not in TRANSLATIONS
]
assert not uncatalogued, ("Untranslated Karaoke Mod page strings", uncatalogued)

# Follow-up: Vitrine-owned target language picker must use Chinese locale when the
# Mod uses zh-Hans, keeping every language tag and saved index exactly unchanged.
lang_src = (SRC / "Shared/LyricsSources/LyricsSources.m").read_text(encoding="utf-8")
tag_anchor = "NSArray<NSString *> *SGLyricsTranslationLanguages(void) {"
assert tag_anchor in lang_src, "Language tag source moved; review persisted setting indices"
tag_start = lang_src.index(tag_anchor)
tag_end = lang_src.index("];", tag_start)
lang_tags = re.findall(r'@"([^"]*)"', lang_src[tag_start:tag_end])
expected_tags = ["", "ar", "zh-Hans", "zh-Hant", "cs", "da", "nl", "en",
                 "fi", "fr", "de", "el", "he", "hi", "hu", "id", "it", "ja",
                 "ko", "nb", "pl", "pt", "ro", "ru", "sk", "es", "sv", "th",
                 "tr", "uk", "vi"]
assert lang_tags == expected_tags, ("Language IDs must remain stable", lang_tags)
assert 'BOOL chinese = SGUseSimplifiedChinese();' in lang_src
assert 'chinese ? @"zh-Hans" : @"en"' in lang_src
assert '[display localizedStringForLocaleIdentifier:tag]' in lang_src
assert '[tag isEqualToString:@"zh-Hans"]' in lang_src and '[names addObject:@"简体中文"]' in lang_src
assert '[tag isEqualToString:@"zh-Hant"]' in lang_src and '[names addObject:@"繁体中文"]' in lang_src
assert contains("Core/SGL10n.h", "FOUNDATION_EXPORT BOOL SGUseSimplifiedChinese(void);")
assert contains("Settings/SGModPage.m", "SGFillCell(cell, SGL(_choices[index])")
assert contains("Settings/SGModPage.m", "SGSetInt(_key, path.row)")
assert contains("Shared/Lyrics/LyricsSettings.m", "SGLyricsTranslationLanguageNames(), 0")

# The iOS 27 guardrail screenshot must never show a raw English NSError to users.
assert TRANSLATIONS["The model's safety guardrails were triggered."] == "触发了模型的安全保护机制"
error_ui = (SRC / "Redesigned/Lyrics/SGRKaraokeView.m").read_text(encoding="utf-8")
assert "if (!error.length || !SGUseSimplifiedChinese()) return error;" in error_ui
assert "NSString *translated = SGT(reason);" in error_ui
assert "if (![translated isEqualToString:reason])" in error_ui
assert 'SGLog(@"lyrics: untranslated translation failure: %@", error)' in error_ui
assert 'return SGT(@"The translation could not be completed. Please try again.");' in error_ui
assert 'message:alertMessage' in error_ui
assert TRANSLATIONS["Apple Intelligence could not translate the song. Please try again."] != "Apple Intelligence could not translate the song. Please try again."
assert "detail.contains(\"safety guardrails\")" in (SRC / "Shared/LyricsTranslation/OnDeviceTranslation.swift").read_text(encoding="utf-8")
guardrail_shown = TRANSLATIONS["Apple Intelligence could not translate the song (%@)."].replace(
    "%@", TRANSLATIONS["The model's safety guardrails were triggered."])
assert guardrail_shown == "Apple 智能无法翻译这首歌曲（触发了模型的安全保护机制）。", guardrail_shown

# Screenshot 2026-10-24: beta.14's What's New sheet showed its title, categories,
# changelog bullets and Continue in English despite all earlier static checks
# passing. Track the actual runtime renderer and GENERATED changelog keys.
whatsnew = (SRC / "App/Onboarding/WhatsNew.m").read_text(encoding="utf-8")
assert "label(SGT(@\"What's New in Vitrine\")," in whatsnew
assert 'stringWithFormat:SGT(@"Version %s"), SG_VERSION' in whatsnew
assert 'SGOnboardingButton(SGT(@"Continue"))' in whatsnew
assert 'NSString *localized = SGT(change.text);' in whatsnew
assert 'UILabel *heading = label(SGT(kind),' in whatsnew
assert contains("App/About/UpdatePage.m", "row.title = SGT(change.text);")
assert contains("App/About/UpdatePage.m", "release.version, SGT(kind),")
assert contains("App/About/UpdateNotice.m", "SGT(changes[i].text)")
for static_key in ("What's New in Vitrine", "Version %s", "Continue", "Features", "Fixes"):
    assert TRANSLATIONS.get(static_key) and TRANSLATIONS[static_key] != static_key, static_key

# Compare against the exact English notes compiled into SGWhatsNewNotes.h by
# scripts/whats-new.sh; neither the CHANGELOG file itself nor commit URLs are changed.
current_version = (ROOT / "version.txt").read_text(encoding="utf-8").strip()
changelog = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
section_match = re.search(r"(?ms)^## \[" + re.escape(current_version) +
                          r"\][^\n]*\n(.*?)(?=^## \[|\Z)", changelog)
assert section_match, ("Missing current release notes", current_version)
release_notes = []
for raw in section_match.group(1).splitlines():
    line = raw.strip()
    if not line.startswith(("* ", "- ")):
        continue
    line = re.sub(r"\s*\(\[[0-9a-f]{6,}\]\([^)]+\)\)\s*$", "", line[2:])
    line = re.sub(r"\[([^\]]*)\]\([^)]+\)", r"\1", line).replace("**", "").strip()
    if line:
        release_notes.append(line)
assert release_notes, ("Release sheet would be empty", current_version)
missing_notes = [line for line in release_notes
                 if line not in TRANSLATIONS or TRANSLATIONS[line] == line]
assert not missing_notes, ("Unlocalized What's New notes", current_version, missing_notes)
assert TRANSLATIONS["AI DJ player in the redesign (#36)"] == "重新设计版新增 AI DJ 播放器（#36）"
assert TRANSLATIONS["Automatic in Lyrics Source, and a switch to prefer word-by-word timing"].startswith("歌词来源新增")
assert TRANSLATIONS["AutoMix blends songs with Spotify's own Automix and crossfade (#41)"].endswith("（#41）")
print(f"PASS: What's New render path and all {len(release_notes)} current release notes translated")


# User screenshot 2026-10-24: karaoke translation menu has Chinese actions
# but renders the Mod-owned "Translated by" heading in English. Root cause:
# the UIMenu title and adjacent UIAction/date labels bypassed SGT entirely.
lyrics_menu = (SRC / "Redesigned/Lyrics/SGRKaraokeView.m").read_text(encoding="utf-8")
assert 'menuWithTitle:SGT(@"Translated by")' in lyrics_menu
assert 'actionWithTitle:SGT(@"Delete This Translation")' in lyrics_menu
assert ': SGT(@"Date unknown");' in lyrics_menu
assert 'actionWithTitle:SGT(_saved.name)' in lyrics_menu
assert '[SGT(@"Translate with ") stringByAppendingString:SGAITranslatorName()]' in lyrics_menu
assert '[SGT(@"Sends the lyrics to ") stringByAppendingString:SGAITranslatorRecipient()]' in lyrics_menu
assert TRANSLATIONS['Translated by'] == '翻译来源'
assert TRANSLATIONS['Delete This Translation'] == '删除此翻译'
assert TRANSLATIONS['Date unknown'] == '日期未知'
assert 'return SGT(@"Translate on iPhone")' in (SRC / "Shared/LyricsTranslation/LyricsTranslation.m").read_text(encoding="utf-8")

# Run-time text may be generated by an interpolator, OS errors or a status
# provider, rather than appearing verbatim in any English literal scan.
sing_src = (SRC / "Shared/Sing/Sing.x").read_text(encoding="utf-8")
assert 'stringWithFormat:SGT(@"Downloading %.0f%%")' in sing_src
assert 'stringWithFormat:SGT(@"Loading the voice model, %.0f s")' in sing_src
assert 'if (sg_stopped ?: sg_refused) return SGT(sg_stopped ?: sg_refused);' in sing_src
assert 'if (SGSingLoaderError()) return [SGT(error) stringByAppendingString:SGT(' in sing_src
assert 'static NSString *runsOnNote(void)' in sing_src
assert 'case SGSingFastReady: return SGT(@"Karaoke runs on the Neural Engine.")' in sing_src
assert TRANSLATIONS['Downloading %.0f%%'] == '正在下载 %.0f%%'
assert TRANSLATIONS['Loading the voice model, %.0f s'] == '正在加载人声模型，已用 %.0f 秒'
loader_src = (SRC / "Shared/Sing/SGSingLoader.m").read_text(encoding="utf-8")
assert 'stringWithFormat:SGT(@"The voice model did not load: %@")' in loader_src
assert 'SGUseSimplifiedChinese() ? SGT(@"Core ML could not load the voice model; diagnostic details are in the logs.")' in loader_src
assert 'stringWithFormat:SGT(@"%.2f GB left to the process")' in loader_src
# The runtime still logs original NSError descriptions for diagnostics and
# none of the underlying model-download, voice-model or audio work is changed.
assert 'SGLog(@"sing: load ' in loader_src
assert 'SGLyricsTranslationLanguages(void)' in (SRC / "Shared/LyricsSources/LyricsSources.m").read_text(encoding="utf-8")
assert 'setObject:_families[(NSUInteger)path.row]' in (SRC / "Shared/Fonts/FontImport.m").read_text(encoding="utf-8") or 'SGZHFontDisplayName(title)' in (SRC / "Shared/Fonts/FontImport.m").read_text(encoding="utf-8")
print("PASS: 2026-10-24 Translated by screenshot, renderer checks and dynamic Karaoke templates")

# Screenshot 2026-10-24: the redesigned player's three top quick actions
# appeared in English although their translations were already in zh-Hans.
# Keep matching the native Spotify row by the ORIGINAL English key / row ID.
quick_source = (SRC / "Redesigned/ContextMenu/ContextMenu.x").read_text(encoding="utf-8")
quick_trio = (
    ("Share", "分享", "square.and.arrow.up", "share", "9"),
    ("Add to Playlist", "添加到播放列表", "text.badge.plus", "add to playlist", "19"),
    ("Add to Queue", "加入播放队列", "text.line.last.and.arrowtriangle.forward", "add to queue", "11"),
)
for english, chinese, symbol, native_title, native_id in quick_trio:
    assert TRANSLATIONS.get(english) == chinese, ("Quick menu translation missing", english)
    source_item = f'@[@"{english}", @"{symbol}", @"{native_title}", @"{native_id}"]'
    assert source_item in quick_source, ("Spotify quick action identity changed", english)
quick_renderer = quick_source.split("- (UIMenu *)quickRow {", 1)[1].split("- (void)refreshQuickRow {", 1)[0]
assert "[UIAction actionWithTitle:SGT(item[0])" in quick_renderer, "Quick action text bypasses SGT"
assert "NSString *quick = item[2];" in quick_renderer, "Quick match key should remain original"
assert "[weakSelf fireQuick:quick];" in quick_renderer, "Quick native handler should not change"
assert "SGT(item[2])" not in quick_renderer, "Do not translate native matcher"
print("PASS: player menu three quick actions localized; native keys / handlers preserved")


# beta.15 regression: the redesigned player's Lyrics Source submenu became a
# live updating popover. The former row renderer was removed by upstream; new
# header/row/placeholder/action text must be localized at their NEW sinks.
player_menu = (SRC / "Redesigned/Player/PlayerMenu.m").read_text(encoding="utf-8")
assert 'title.text = SGT(@"Lyrics Source");' in player_menu
assert 'automatic.title = SGT(@"Automatic");' in player_menu
assert 'automatic.subtitle = current ? SGT(@"As the order chooses") : SGT(SGLyricsCreditFor(track));' in player_menu
assert 'row.title = SGT(SGLyricsProviderFor(key).name);' in player_menu
assert 'row.subtitle = offer ? timingText(offer.karaokeLines) : SGT(@"Asking…");' in player_menu
assert 'none.title = SGT(@"No Source Has Lyrics");' in player_menu
assert 'actionWithTitle:SGT(@"Lyrics Source") image:symbol(@"quote.bubble")' in player_menu
assert 'open.subtitle = SGT(SGLyricsCreditFor(track));' in player_menu
assert 'if (row.key) SGLyricsChooseSource(track, row.key);' in player_menu
assert 'else SGLyricsChooseAutomatic(track);' in player_menu
assert 'SGLyricsOffersDidChangeNotification' in player_menu
assert TRANSLATIONS["Asking…"] == "正在查询…"
translator = (SRC / "Shared/LyricsTranslation/LyricsTranslation.m").read_text(encoding="utf-8")
assert "SGOnDeviceTranslatorRows(void)" in translator
for k in ("Apple's Translate in the lyrics' translate menu",
          "Apple Intelligence in the lyrics' translate menu",
          "Auto mix", "Auto mix in the context menu"):
    assert k in TRANSLATIONS and TRANSLATIONS[k] != k, k
assert "SGOnDeviceTranslatorRows()" in (SRC / "App/Pages.m").read_text(encoding="utf-8")
assert current_version == '1.0.0-beta.24'
assert len(release_notes) == 6, ('beta.24 release notes unexpectedly changed', release_notes)
# The beta.15 source adds two translation settings rows to App/Pages.m.
# The independent UIKit settings harness must provide both stubs too; a missing
# symbol used to fail linking after all localization scans had passed.
harness_stub = (ROOT / "harness/mod-settings/stubs.m").read_text(encoding="utf-8")
assert 'NSArray<SGModRow *> *SGOnDeviceTranslatorRows(void)' in harness_stub
assert 'SGKeyLyricsTranslateOnDevice' in harness_stub
assert 'SGKeyLyricsAppleIntelligence' in harness_stub
print("PASS: beta.24 6 release notes and preserved live lyrics source panel UI localized")


# AI-KEY-20261024 screenshot (beta.15): OpenAI-compatible API key alert has
# Chinese Cancel / Paste Key but the dynamically assembled title and provider
# note remained English. The Model row was missing its translated catalog key.
# Audit the producer (provider table), the renderer (askForKey), and all three
# provider notes; the previous generic literal/UI audits missed the indirection.
ai_source = (SRC / "Shared/LyricsTranslation/LyricsTranslation.m").read_text(encoding="utf-8")
provider_table = ai_source.split("static const SGAIProvider kProviders[] = {", 1)[1].split(
    "static const NSUInteger kProviderCount", 1)[0]
provider_ids = ("gemini", "openai", "anthropic")
for provider_id in provider_ids:
    pat = (r'\{\s*@"' + provider_id + r'",\s*@"[^"]+",\s*(?:nil|@"[^"]+"),\s*'
           r'@"[^"]+",\s*((?:@"(?:\\.|[^"\\])*"\s*)+),')
    match = re.search(pat, provider_table)
    assert match, ("Provider key-note definition changed", provider_id)
    note = "".join(json.loads(t[1:]) for t in re.findall(r'@"(?:\\.|[^"\\])*"', match.group(1)))
    assert note in TRANSLATIONS and TRANSLATIONS[note] != note, ("Untranslated provider API-key note", provider_id)
key_dialog = ai_source.split("static void askForKey(void) {", 1)[1].split("static void askForModel(void) {", 1)[0]
assert 'SGT(p->keyNote)' in key_dialog, "Provider note bypasses localization"
assert 'stringWithFormat:SGT(@"%@ API key"), SGT(p->name)' in key_dialog, "API-key title bypasses localization"
assert 'SGT(@"Copy the key, then tap Paste Key.")' in key_dialog, "Instructions bypass localization"
assert 'storeSecret(p, kKeyAccount, key);' in key_dialog, "Protected key storage changed"
assert 'storeSecret(p, kServerAccount,' in key_dialog, "Protected server storage changed"
assert 'board.items = @[];' in key_dialog, "Secret clipboard cleanup changed"
assert 'configure(field, kOpenAIDefaultURL);' in key_dialog, "Protected server field changed"
for english, chinese in (("%@ API key", "%@ API 密钥"),
                         ("OpenAI-compatible", "OpenAI 兼容接口"),
                         ("Model", "模型"),
                         ("API key", "API 密钥"),
                         ("Other…", "其他…"),
                         ("Copy the key, then tap Paste Key.", "请复制 API 密钥，然后点击“粘贴密钥”。")):
    assert TRANSLATIONS.get(english) == chinese, ("Missing screenshot translation", english)
assert 'SGMenuRow(@"Model", modelMenu(chosen())' in ai_source
assert 'SGStatActionRow(@"API key",' in ai_source
mod_rows = (SRC / "Settings/SGModPage.m").read_text(encoding="utf-8")
assert 'SGModRow *row = SGStatRow(title, value);' in mod_rows
assert 'row.title = title;' in mod_rows and 'SGFillCell(cell, SGL(row.title), shownSubtitle(row)' in mod_rows
assert 'actionWithTitle:SGL(name)' in mod_rows
for template in ("%@'s filters blocked this song's lyrics.",
                 "The song is too long for one answer from %@.",
                 "%@ declined to translate the song.",
                 "Add a %@ API key%@ in Mod Settings > Lyrics first."):
    assert ('stringWithFormat:SGT(@' + json.dumps(template, ensure_ascii=False) + ')') in ai_source, template
    assert template in TRANSLATIONS
assert 'hasModel(p, modelID) ? @"" : @" and choose a model"' in ai_source
print("PASS: AI-KEY-20261024 dynamic provider notes, alert title, settings rows and key storage")


# Upstream beta.16: the following Mod UI sinks are new and bypass the older
# screenshot cases. Catalog additions alone are not enough for coverage.
batch_ui = (SRC / "Shared/LyricsTranslation/BatchTranslation.x").read_text(encoding="utf-8")
for needle in (
    'NSString *rowTitle = SGT(isAlbum ? @"Translate Album" : @"Translate Playlist");',
    'actionWithTitle:SGT(@"Translate on iPhone")',
    'actionWithTitle:SGT(@"Translate with Apple Intelligence")',
    'actionWithTitle:SGT(@"No Translator Configured")',
    'action.subtitle = SGT(@"On this iPhone")',
    'SGT(@"Sends the lyrics to ")',
    'SGT(@"Translating %@")',
    'localizedBatchError(err)',
    'stringWithFormat:SGT(@"%lu of %lu songs…")',
):
    assert needle in batch_ui, ("beta.16 batch translation renderer missing", needle)
assert 'self.accessibilityIdentifier = @"spotifyglass.batchTranslate"' in batch_ui
assert 'SGBatchTranslateURI(uri, SGBatchTranslationEngineOnDevice, strongWindow)' in batch_ui
notice = (SRC / "Shared/AlbumQueue/AlbumQueueMenu.x").read_text(encoding="utf-8")
assert 'title = SGT(title);' in notice and 'detail = SGT(detail);' in notice
assert 'stringWithFormat:SGT(@"%@, %@")' in notice
assert (SRC / "Redesigned/Player/PlayerVolume.m").read_text(encoding="utf-8").find('self.accessibilityLabel = SGT(@"Volume");') >= 0
assert '#import "Core/SGL10n.h"' in (SRC / "Redesigned/Player/PlayerVolume.m").read_text(encoding="utf-8"), "Volume.m missing SGT declaration"
icon = (SRC / "Shared/AppIcon/AppIcon.m").read_text(encoding="utf-8")
assert 'setAlternateIconName:icon' in icon
assert 'return SGT(name ? [name stringByReplacingOccurrencesOfString:@"_" withString:@" "] : @"Default");' in icon
assert 'message:SGT(@"The icon could not be changed. Please try again.")' in icon
pages = (SRC / "App/Pages.m").read_text(encoding="utf-8")
assert 'SGLyricsRomanisedReplaceRow()' in pages and 'SGRLyricsHideRow()' in pages
assert '@"What a tap on the cover opens"' in pages
player = (SRC / "Shared/Player/PlayerSettings.m").read_text(encoding="utf-8")
assert 'SGLockScreenTranslationRow()' in player
harness = (ROOT / "harness/mod-settings/stubs.m").read_text(encoding="utf-8")
assert 'ROW(SGLockScreenTranslationRow)' in harness
assert 'ROW(SGLyricsRomanisedReplaceRow)' in harness
assert 'ROW(SGRLyricsHideRow)' in harness
home = (SRC / "Redesigned/Home/HomeSettings.m").read_text(encoding="utf-8")
assert '@"Show Top picks heading"' in home
assert '@"Title stays on scroll"' in home
appearance = (SRC / "Redesigned/Kit/SGRAppearanceSettings.m").read_text(encoding="utf-8")
assert '@"Full bleed covers"' in appearance
lyrics_settings = (SRC / "Shared/Lyrics/LyricsSettings.m").read_text(encoding="utf-8")
assert 'SGLockScreenTranslationRow' in lyrics_settings
assert 'SGLyricsRomanisedReplaceRow' in lyrics_settings
ai_settings = (SRC / "Shared/LyricsTranslation/LyricsTranslation.m").read_text(encoding="utf-8")
for needle in ('SGT(@"Thinking")','SGT(@"Timeout")','SGT(@"Songs per batch")',
               '@"Batch prompt"','@"Skip saved translations"',
               'stringWithFormat:SGT(@"%@ s")','stringWithFormat:SGT(@"%ld s")'):
    assert needle in ai_settings, ("beta.16 AI settings renderer missing", needle)
for key in ("Show Top picks heading","Full bleed covers","Lock screen translation",
            "In place of original","Agent button","Batch prompt","Skip saved translations",
            "Language not downloaded","Open Settings","No Translator Configured",
            "Download %@ and %@ in Settings > Apps > Translate > Languages, then try again."):
    assert TRANSLATIONS.get(key) and TRANSLATIONS[key] != key, ("beta.16 missing translation", key)
assert TRANSLATIONS['a 20th Anniversary app icon to pick in Appearance (#69)'] == '外观设置新增 20 周年纪念应用图标可供选择（#69）'
print("PASS: beta.16 added settings, batch translation, error, and accessibility render paths")

# Build safety: an Objective-C / Logos translation unit that calls SGT() or
# SGUseSimplifiedChinese() must import their declaring header directly.
# A transitive SGCore import does NOT declare the localization helpers. Both
# beta.16 failures (PlayerVolume.m, BatchTranslation.x) were missed by earlier
# dictionary-only audits, then rejected by clang as implicit int declarations.
for source in SRC.rglob("*"):
    if source.suffix not in {".m", ".mm", ".x"} or source.name == "SGL10n.m":
        continue
    implementation = source.read_text(encoding="utf-8")
    if "SGT(" in implementation or "SGUseSimplifiedChinese(" in implementation:
        assert '#import "Core/SGL10n.h"' in implementation or '#include "Core/SGL10n.h"' in implementation, (
            "Localization helper used without its declaration", str(source.relative_to(SRC))
        )
print("PASS: all translation units using SGT/SGUseSimplifiedChinese import the header")

print(f"PASS: {checked} screenshot strings resolve exactly; 31 localized language choices, guardrail-error fallback, duplicate-case protection, dynamic templates, and raw IDs checked")

# beta.24: translate visible text only. The button behavior and DJ request are keyed on English.
toast = (SRC / "Shared/SponsorBlock/SGSponsorBlockToast.m").read_text(encoding="utf-8")
assert 'setTitle:SGL(buttonTitle ?: @"Action")' in toast
assert '[buttonTitle isEqualToString:@"Skip"]' in toast
assert 'stringWithFormat:SGL(@"Skipped %@ (%@)")' in toast
assert TRANSLATIONS["Skipped %@ (%@)"] == "已跳过%@（%@）"
assert TRANSLATIONS["Undo"] == "撤销"
assert contains("Shared/Player/DJPick.x", 'SGPBString(1, @"Surprise me with a new mix based on my taste.")')
assert contains("Shared/Player/DJQueue.x", 'title:@"Couldn\'t change DJ set"')
assert contains("Shared/AlbumQueue/AlbumQueueMenu.x", "detail = SGT(detail);")
assert TRANSLATIONS["Couldn't change DJ set"] == "无法切换 DJ 曲目组"
assert 'SGLyricsFetchAgain(track)' in player_menu
assert 'SGL(SGT(' not in (SRC / "Shared/Haptics/SGHapticRelay.m").read_text()
print("PASS: beta.24 SponsorBlock, DJ notices, request payload and lyrics refresh")
