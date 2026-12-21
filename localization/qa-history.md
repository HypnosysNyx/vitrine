# Vitrine zh-Hans: regression and root-cause history

Purpose: Every screenshot regression must identify a root cause, fix the visible render path, and add a permanent check. Keep this record usable as source material for a future reusable Mod-localization Skill.

## Rules for all rounds

- Scope is **Vitrine-owned interfaces**, including third-party names or descriptions **shown inside Mod selectors** (use English plus Chinese description where needed). Do not alter native Spotify/iOS screens, Apple-owned UI, original IDs, font family names, hardware device names, AutoEq paths or saved selectors.
- First review previous screenshots and open issues, then inspect new screenshots. The acceptance criterion is the **rendered UI**, not the number of dictionary entries.
- For every missed literal, inspect its actual path from producer to renderer, including dynamically formatted strings, Swift-originated error text, composed status labels, and attributed text.
- Add coverage assertions for the **exact string key and its call site**. Tests cannot claim on-device verification.
- Keep `i18n/zh-hans` isolated from `main`; verify CI compile before making a new IPA and run a separate on-device acceptance pass.

## Feedback batch 4 — 2026-10-23

| Screenshot | Observed missing Chinese | Root cause | Code correction | Permanent check |
|---|---|---|---|---|
| IMG_1820 | Karaoke title, model-download message, and OK button; card status | The card's alert bypassed `SGT`; missing-model text was formatted before lookup; the status had `ⓘ` appended before translation | Translate title/actions in `SGSingCard.m`, localize format templates in `Sing.x` before substitution, and translate the base status before decorating it | `scripts/check-zh-hans-coverage.py`: exact model key and alert/status display call sites |
| IMG_1821 | `After 5 s` and Spatial voice settings footer | Dynamic slider formatter had no translation lookup, and entire footer was absent from catalog | Format with `SGT(@"After %.0f s")` and add exact full footer to catalog | Exact source-key checks for slider and footer; placeholder verification |
| IMG_1822 | Apple Intelligence: `The model refused to answer.` in a Vitrine alert | Previous patch only handled one partial-translation template, but other Swift-generated error forms still reached the alert without localization | Localize known Swift error wrappers and reasons at the Mod alert boundary; preserve unknown OS reasons as explicitly labelled original diagnostics | Exact error wrapper/known reason keys and `localizedTranslationError` call-path check |

**Pre-install status:** static checks and CI compilation are separate from on-device verification. Do not label any batch 'fully fixed on device' before installing the matching SHA build and confirming the same pages.

**Recurrence prevention:** This batch checks previous exact screenshot assertions as well as new call paths. A future occurrence of the same issue should become a failing check rather than another untracked screenshot.

## Follow-up: voice-model download confirmation — 2026-10-23

- **Observed:** Vitrine Karaoke's “下载人声模型？” alert had localized title and buttons, but its body still read “210.4 MB from Hugging Face. It waits for Wi-Fi ...”.
- **Root cause:** `Shared/Sing/SingSettings.m` composed a localized-looking alert from **untranslated fragments**. It passed a `stringWithFormat:` result with a concrete model size to `SGT(message)`, which cannot match the catalog's placeholder-based keys.
- **Fix:** Translate the main format **before insertion** and likewise translate optional download failure text, model update notice, device compatibility footnotes, cellular data prompt, partially downloaded progress, and removal confirmation. Do not touch model download choices, network behavior, device IDs, or the source brand “Hugging Face”.
- **Regression prevention:** The screenshot-coverage test now checks these exact template keys **and** their `SGT` call sites, and ensures no substantial untranslated English literal remains in the Mod Karaoke settings source.
- **Additional testing failure discovered:** The Python `CASES` dictionary had **two** `Shared/Sing/SingSettings.m` entries. The later one silently overwrote the earlier one, so the previously reported pass count excluded some tests. They are now merged, and the test uses Python's AST to fail when a duplicate `CASES` group is introduced.
- **Acceptance:** Only static assertions and successful macOS compilation are evidence of source correctness; re-test on a phone using the build from the exact new commit to verify rendered text.


## Follow-up: iOS 27 guardrail error and target-language list — 2026-10-23

| UI / feedback | Root cause | Fix | Permanent acceptance |
|---|---|---|---|
| Vitrine player: Apple Intelligence translation error displays “The model's safety guardrails were triggered.” after a Chinese prefix | The Mod's error wrapper translated the known prefix, but deliberately appended unfamiliar OS NSError descriptions as raw English; the Swift error enum also does not identify all iOS 27 bridge forms | In the **Vitrine alert only**, recognize the precise safety guardrail reason in the catalog. For unrecognized OS messages display a generic Chinese explanation and retain the original in diagnostic logs, rather than showing raw English. Swift classifies recognizable guardrail descriptions into the existing safe failure case; translation/safety policy is unchanged | Guardrail screenshot exact key and text; assert all known wrapper/fallback paths are Chinese, partial-translation counts stay specific, and non-Chinese UI still uses original errors |
| Vitrine > Lyrics > Translation language lists Arabic, Chinese, etc. in English | \`SGLyricsTranslationLanguageNames()\` always constructed English labels from the fixed \`NSLocale("en")\`, bypassing the rest of the Mod's localization | When the existing Mod language detector selects Simplified Chinese, use \`NSLocale("zh-Hans")\` for language **display names** and explicitly show \`简体中文\` / \`繁体中文\`; keep 31 original BCP-47 language tags, their order, selection index, translation requests and non-Chinese display logic unchanged | Assert all 31 raw tags and their order are unchanged; inspect the actual Vitrine picker display method and index persistence. Final visual verification needs the IPA of the matching commit |

**Avoid repeating:** Dynamic text, locale-derived labels and OS-provided errors are not necessarily literal strings in source files. Pure literal scans and dictionaries cannot prove they are localized; inspect each **producer-to-renderer** path and require a targeted render-path assertion. Never conflate static QA/CI success with on-device acceptance.

## Upstream beta.14 synchronization — 2026-10-24

- **Upstream source:** My-Name-Is-Jeff/vitrine at `f5473f76958b22232f6034443b4af84107729dbb` (beta.14 plus its latest commit on 2026-10-23).
- **Previously localized source:** HypnosysNyx/vitrine `i18n/zh-hans` at `98aca931d12a604f9fab5742dab5a4ddc662d7b5`.
- **Merge:** Seven file-level textual conflicts reviewed and resolved; retained upstream behavior for its revised AI translator, saved translations, lyrics settings, redesigned navbar and karaoke translation menu while preserving localized UI calls.
- **Translation updates:** Catalog increased from 1,058 to 1,074 entries. Localized new Keychain clearing confirmations, split-tab accessibility labels, word-level timing option, API key/model prompts and AI translation settings. Regenerated `Core/SGL10n.m`.
- **Verified locally:** `sync-zh-hans.py --check`, `check-zh-hans-coverage.py` (52 screenshot cases), `check-zh-hans-placeholders.py`, `audit-mod-ui-literals.py` (297 files), `check-layers.sh`, and `git diff --check`.
- **macOS compilation:** PR head `95e44c5` passed [macOS workflow run 39991312030](https://github.com/HypnosysNyx/vitrine/actions/runs/39991312030): localization checks, Xcode setup, appearance/settings harnesses and tweak compile/link all succeeded. PR #1 was merged at `c217a3f` on 2026-10-24. This step did **not** generate an IPA.
- **Still not verified:** Installation of a build from the merged code on a real iPhone or screenshot-based visual acceptance. Do not present this as a device-tested IPA release.


## Screenshot: beta.14 What's New sheet entirely English — 2026-10-24

- **Observed on iPhone:** The first-run sheet displayed “What's New in Vitrine”, “Version 1.0.0-beta.14”, “Features”, all release descriptions (e.g. AI DJ, Automatic lyric source, AutoMix) and “Continue” in English despite Simplified Chinese locale.
- **Root cause:** `App/Onboarding/WhatsNew.m` formatted fixed labels without `SGT` and passed `SGUpdateChangesIn(SGWhatsNewNotes)` strings directly from the generated `CHANGELOG.md` header to the UI, bypassing the translation dictionary. `scripts/audit-mod-ui-literals.py` missed the dynamically sourced text, and screenshot QA did not assert this renderer.
- **Fix:** Translate UI literals and the original changelog text at the display boundary before optional first-character capitalization, while keeping the source markdown, links, kinds and update-seen preference keys unchanged. Added Chinese entries for all 64 release-note lines in beta.14 and used the same translated presentation in Mod's update page and notice.
- **Permanent regression:** `scripts/check-zh-hans-coverage.py` now asserts the What's New title, version format, category heading, Continue button, row renderer, and parsing of the exact current-version notes from `CHANGELOG.md`; missing translations for newly released notes must fail CI, rather than silently shipping English.
- **Not yet verified:** matching-SHA IPA build and device screenshot; source/tests alone do not establish visual acceptance. Reinstalling a corrected build with the same version does not automatically reopen a sheet already marked seen.


## Full Mod UI pass: lyrics source attribution and dynamic strings — 2026-10-24

- **Screenshot:** The redesigned lyrics translate menu renders “Translated by” above the saved translation and source Apple Intelligence, while neighboring settings already show Chinese. The English **menu heading**, “Delete This Translation” action, unknown-date fallback and on-device translator name are Mod-owned, not Spotify native labels.
- **Root cause:** That `UIMenu menuWithTitle` directly consumed `@"Translated by"` instead of an `SGT` lookup. The previous auditor only recognized row helpers, missing UIKit menu/action/direct label sinks. More cross-repo inspection revealed bypasses in AI translation provider sheets, effects, local-file editing, settings backup, font import, player timing, home/context menus, update summaries, accessibility labels, and Karaoke progress/error producers.
- **Correction:** Localize text at the display boundary, and translate formatting templates **before** interpolating changing numbers or model details. Keep Apple Intelligence, Spotify, hardware and provider names; preserve original language tags, API values, keys and IDs. Avoid localizing Spotify-native action titles passed through the redesign's context-menu bridge. Known Core ML failures are described in Chinese while their raw NSError details remain in existing diagnostic logs.
- **Coverage:** The new `scripts/audit-mod-ui-renderers.py` asserts that direct UIKit action/menu/label literals are localized and every direct `SGT(@"…")` lookup exists in the catalog, with only technical `GraphicEQ`/`sl_pk_...`/Spotify URI examples excepted. `check-zh-hans-coverage.py` gains producer-to-renderer assertions for this screenshot and Karaoke dynamic status formatting; both run in macOS CI.
- **QA limitation:** These are static render-path and compiler guards, **not device screenshots**. The generated IPA must match the exact SHA and still needs user-side verification. A complete runtime guarantee is not possible from static source examination alone.

## 2026-10-24 — redesigned player top quick-actions untranslated

- **Screenshot:** The upper three quick actions in the Vitrine redesigned player context menu showed “Share”, “Add to Playlist” and “Add to Queue”, even while speed/pitch, artwork, visualization, and lyric-source options appeared in Simplified Chinese.
- **Producer → renderer root cause:** `quickItems()` in `tweak/Sources/Redesigned/ContextMenu/ContextMenu.x` stores each item as `[visible English title, SF Symbol, Spotify original English row matcher, native row ID]`. `quickRow` passed `item[0]` directly to `UIAction actionWithTitle:`, bypassing `SGT`. All three titles were already translated in `localization/zh-Hans.json`, so simply adding catalog entries or scanning string literals did not detect this issue.
- **Fix:** Apply `SGT(item[0])` only at the actual `UIAction` title renderer. Preserve the source English labels, `item[2]` / `item[3]` row-identification keys, SF Symbols, and `fireQuick:quick` tap handler exactly.
- **Regression:** `scripts/check-zh-hans-coverage.py` now checks the exact three catalog translations, the original four-field quick-item tuples, the translated UIAction renderer, and unchanged native matching/dispatch. The regression fails against the older shipped source.
- **Validation needed:** matching-commit CI compile and on-device screenshot of all three translated quick actions and their correct tap actions. Build or dictionary checks alone do not prove device output.


## Upstream v1.0.0-beta.15 official tag synchronization — 2026-10-24

- **Source:** Upstream tag `v1.0.0-beta.15` (`b5fbe77da2567203bc4ce67d5fe826cc0822f020`); do not include later `upstream/main` commits.
- **Old localized base:** `d6057c29ebb580b815f2491567d47d514a1b736a` (beta.14 with three quick action buttons localized).
- **Conflict resolution:** `App/Pages.m` preserved the localized Translation heading and introduced new on-device translator switches. `Redesigned/Player/PlayerMenu.m` accepted upstream's new live lyrics source panel, then localized the title, header, source names, querying placeholder and subheadings without changing source selection keys or handlers.
- **Translation updates:** Added all seven exact beta.15 release note keys, plus on-device translation toggle descriptions, auto mix flags, and the panel's `Asking…` state. Updated compiled `SGL10n.m` from the JSON.
- **Permanent tests:** `check-zh-hans-coverage.py` asserts actual beta.15 source-panel producer to renderer, state text, new translator rows, source selection keys, current version and exact count of release notes. Preserve prior 'Translated by' and quick action regression checks.
- **Remaining verification:** Exact merged-SHA CI compilation and genuine iPhone screen / click checks. Static checks alone are not device acceptance.

- **Apple brand name:** The new Apple Intelligence switch uses `SGT` with an intentionally unchanged branded display value, while the explanatory subtitle is localized. Stored flags remain unchanged.

- **CI repair (2026-10-24):** Initial macOS settings harness link failed with undefined symbol `_SGOnDeviceTranslatorRows`; the production function exists in beta.15 but isolated `harness/mod-settings/stubs.m` omitted the new two-row stub. Added matching test-only switch stubs using the same flag identifiers, plus a permanent harness completeness assertion. This changes no production app logic.


## 2026-10-24 — AI API key alert and model/settings labels (beta.15)

- **Real iPhone screenshot:** The `OpenAI-compatible API key` alert body was in English although its Cancel and Paste Key actions were already Chinese. The behind-the-dialog `Model` row was English too. The on-screen iOS URL keyboard is OS-owned and excluded.
- **Root cause:** `Shared/LyricsTranslation/LyricsTranslation.m::askForKey` built its title by `stringWithFormat:@"%@ API key"` *before* translation and concatenated a provider `keyNote` with the English Paste Key instruction. The note is stored indirectly in the `SGAIProvider` table (three providers), which existing direct-UIKit and literal audits did not follow. `Model`, `API key`, and several value/status menu labels lacked catalog entries despite `SGModPage` already applying `SGT` in renderers.
- **Fix:** Translate the title format before interpolation and the provider's original `keyNote` plus separate Paste Key instruction before building the visible alert. Add exact Simplified Chinese for Gemini, OpenAI-compatible and Anthropic notes; translate adjacent Mod-owned rows and model choices, leaving model names, network addresses, provider tags, keys, Keychain storage, clipboard cleanup, request body and URLs unchanged. Also translate dynamic AI-request diagnostic templates before interpolating provider names or HTTP status codes, without changing error classification or network behavior.
- **Regression:** `AI-KEY-20261024` asserts actual provider table notes and exact catalog values, producer→alert display sinks, Mod settings menu display lookup, and preserved key/server storage and clipboard cleanup. The prior build's source fails this new check. Re-run catalog sync, placeholder checks, source audit and macOS compile.
- **Not yet verified:** A matching-SHA IPA and iPhone screenshots for Gemini/OpenAI-compatible/Anthropic API-key alerts plus Model menu and tap behavior.


## Upstream beta.16 official release synchronization — 2026-11-12

- Baseline: official upstream tag v1.0.0-beta.16, published 2026-10-25, with 42 commits beyond beta.15. Excludes later, unreleased upstream main commits.
- Merge reconciliation: preserve all existing beta.15 localization work and screenshot regressions, plus the upstream batch-translator, lock-screen translation, romanized text, full-bleed cover, pinned home title, new album/player controls, and haptics.
- New source-to-render localization: translate the 40 exact upstream release-note strings in the What's New pane; new batch translation action and status strings, dynamically formatted provider responses, Swift language-download errors, new home/cover/AI settings, icon display name, and volume accessibility label. Preserve English identifiers/keys, backend transport values, and the original icon resource keys.
- Regression: assert actual UIKit action/notice paths, formatter templates before interpolation, unchanged stored identifiers, compiled JSON dictionary, exact 40 release-note keys, and the previous beta.15 API-key, Karaoke, and quick-action cases.
- Verification: static checks, macOS harness compilation and linking, matching-SHA IPA, and real device validation are separate gates. Do not claim a device has been verified from static checks alone.


## 2026-11-12 — beta.16 compile failure: missing localization import

- GitHub Actions PR #7 run `43067019467`, attempt 2: final tweak compile stopped at `Sources/Redesigned/Player/PlayerVolume.m:110` with undeclared `SGT`; ARC `int` to `NSString *` errors were secondary.
- Cause: the new Volume VoiceOver label used `SGT(@"Volume")` but the translation unit omitted `#import "Core/SGL10n.h"`.
- Fix: import the existing localization header; do not change runtime volume behavior or spoken label.
- Regression: `check-zh-hans-coverage.py` now tests both the localized label and required header. Mac CI/full tweak linking and on-device checks still required.


## 2026-11-12 — beta.16 batch translation compile fix and full-source include check

- macOS Intel Actions run `43076007965` passed localization, dependencies and settings harnesses, but full tweak compile failed at `Sources/Shared/LyricsTranslation/BatchTranslation.x:142` because `SGT` and `SGUseSimplifiedChinese` were used without declaration. ARC string errors were cascading compiler diagnostics.
- Added `#import "Core/SGL10n.h"` to the batch source. No batch behavior, API handling, user data, persisted IDs, or translated text was changed.
- Added a project-wide regression covering every Objective-C/Logos implementation file using these helpers, requiring a direct localization-header import; this would catch both this failure and the previously fixed `PlayerVolume.m` failure before macOS compilation.
- The CI build still needs a fresh full compile and a separate IPA build, followed by real-device verification.

## 2026-12-21 · beta.24 中文迁移

- 上游新增多语言设置，旧版按设备首选语言直接翻译会与手动选择冲突。统一从上游语言选择读取，简中表缺项时再查扩展词库，保留其他语言和用户数据。
- 按新版本的暂停下载状态、标签编辑器、歌词来源菜单和显示时翻译机制迁移 52 项既有截图回归，补齐六条更新说明。加入独立进程语言选择测试，覆盖简中、英文、繁中和德语。
- 本地完成词库、占位符、源码渲染路径与 C 测试。静态检查不代表真机验收。需在对应构建上复核语言切换、歌词弹窗、播放器菜单及可选 Pixie 页面。

独立复核后补齐 SponsorBlock 跳过提示、DJ 失败原因、简中地区码和非中文回退。保留原始 Skip 判断与 DJ 请求。两处静态说明中的 “100% is” 和 “100% can” 被通用扫描器识别成带空格的 %i、%c；对应歌词效果和亮度说明不调用格式化函数。仓库格式检查与上游 11 份语言表检查均通过。
