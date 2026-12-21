// What Mod Settings' main page links to and reads, stood in for: every page is an empty page of its own
// name, the values beside the chevrons are what a fresh install reads, and the update check does nothing.
#import <UIKit/UIKit.h>
#import "Core/SGCore.h"
#import "Settings/SGModPage.h"
#import "App/ModSearchPage.h"
#import "Shared/LyricsTranslation/LyricsTranslation.h"

extern BOOL SGHarnessWarning;

static UIViewController *blank(NSString *title) {
    return [[SGModPage alloc] initWithTitle:title intro:nil sections:@[] footer:nil];
}

#define PAGE(name) UIViewController *name(void) { return blank(@#name); }
PAGE(SGAboutPage) PAGE(SGAdsSettingsPage) PAGE(SGAllFlagsPage) PAGE(SGArtistBlockSettingsPage) PAGE(SGDSPSettingsPage) PAGE(SGAutoMixSettingsPage)
PAGE(SGGesturesSettingsPage) PAGE(SGHeadGesturesSettingsPage) PAGE(SGHomeSettingsPage) PAGE(SGLabsPage)
PAGE(SGListeningStatsPage) PAGE(SGLiveActivitySettingsPage) PAGE(SGLockScreenWidgetPage) PAGE(SGNavbarSettingsPage)
PAGE(SGNowPlayingBarSettingsPage) PAGE(SGQueueSettingsPage) PAGE(SGRAlbumSettingsPage) PAGE(SGRArtistSettingsPage)
PAGE(SGRNavbarSettingsPage) PAGE(SGRHomeSettingsPage)
PAGE(SGSingSettingsPage) PAGE(SGSpatialVoiceSettingsPage) PAGE(SGVibrationsSettingsPage)
UIViewController *SGRPlayerSettingsPage(NSArray *more) { return blank(@"SGRPlayerSettingsPage"); }
UIViewController *SGRLyricsSettingsPage(NSString *title, NSString *intro, NSArray<SGModSection *> *sections) { return blank(title); }

#define ROW(name) SGModRow *name(void) { return SGPageRow(@#name, ^UIViewController *{ return nil; }); }
NSArray<SGModRow *> *SGAITranslatorRows(void) { return @[SGPageRow(@"SGAITranslatorRows", ^UIViewController *{ return nil; })]; }

// beta.15: a settings-page harness must stand in for the two new on-device
// translator switches. Use the same stored keys as the real Mod; no AI/OS
// translation service is invoked by this isolated UI test.
NSArray<SGModRow *> *SGOnDeviceTranslatorRows(void) {
    return @[
        SGSwitchRow(@"Translate on iPhone", @"Apple's Translate in the lyrics' translate menu", SGKeyLyricsTranslateOnDevice),
        SGSwitchRow(@"Apple Intelligence", @"Apple Intelligence in the lyrics' translate menu", SGKeyLyricsAppleIntelligence),
    ];
}

ROW(SGAppIconRow) ROW(SGGlassLyricsRow) ROW(SGLockScreenLyricsRow) ROW(SGLyricsMeaningsRow)
ROW(SGLyricsTranslationLanguageRow) ROW(SGLyricsWordTimingRow) ROW(SGRLyricsTextSizesRow) ROW(SGLyricsDelayRow)
ROW(SGSavedTranslationsRow) ROW(SGTranslateEverySongRow)
ROW(SGLockScreenTranslationRow) ROW(SGLyricsRomanisedReplaceRow) ROW(SGRLyricsHideRow)
NSArray<SGModRow *> *SGAppFontRows(void) { return @[]; }
NSArray<SGModRow *> *SGNativeAppearanceRows(void) { return @[]; }
NSArray<SGModRow *> *SGRAppearanceRows(void) { return @[]; }
SGModSection *SGRGlassSection(void) { return nil; }
SGModSection *SGLyricsSourcesSection(BOOL namingSource) { return SGSection(nil, @[]); }
NSArray<SGModSection *> *SGNativePlayerScreenSections(void) { return @[]; }
NSArray<NSDictionary *> *SGBlockedArtists(void) { return @[]; }

NSString *SGDSPSummary(void) { return @"Off"; }
NSString *SGAutoMixSummary(void) { return @"Off"; }
NSString *SGSingSummary(void) { return @"Off"; }
// An iPhone that reads headphone motion, with Spatial voice off.
BOOL SGSingSpatialAvailable(void) { return YES; }
BOOL SGSingSpatial(void) { return NO; }

void SGCheckForUpdate(BOOL force) {}
void SGWatchForUpdates(void) {}
// Signing.m is the real one: its row stays away while the harness's own signature is sound, and its
// "Signed until" row shows once the .app holds an embedded.mobileprovision (README).
BOOL SGOnboardingShowing(void) { return NO; }
// Environment.m's red row, as a phone with EeveeSpotify injected too shows it.
NSArray<SGModRow *> *SGEnvironmentWarningRows(void) {
    if (!SGHarnessWarning) return @[];
    return @[SGWarningRow(@"EeveeSpotify is injected too", @"Tap to see what that changes", ^{})];
}
// The Lyrics page's Romanized lyrics row (Shared/Lyrics/Romanise.m).
SGModRow *SGLyricsRomanisedRow(void) { return SGOptionRow(@"Romanized lyrics", nil, @"spotifyglass.harness.romanised"); }
// The lock screen's source order row (MotionSources.m), for AnimatedArtworkSettings.m.
SGModRow *SGMotionSourcesRow(void) { return SGStatRow(@"Sources", ^NSString *{ return @"Canvas, Apple Music"; }); }

// beta.24 modules outside this isolated settings target.
PAGE(SGRLibrarySettingsPage) PAGE(SGLanguagePage)
ROW(SGRSearchCodesRow) ROW(SGRSearchResultColorRow)
NSString *SGLanguageSummary(void) { return @"English"; }
SGModSection *SGDJLabsSection(void) { return nil; }
SGModSection *SGDJSettingsSection(void) { return SGSection(nil, @[]); }
NSArray<NSString *> *SGDSPSettingsSearchTerms(void) { return @[]; }
NSArray<NSString *> *SGRNavbarSearchTerms(void) { return @[]; }
void SGPlayerRememberSpeedPitchChanged(BOOL on) {}
BOOL SGHapticAddonOutdated(void) { return NO; }
BOOL SGHapticRelayAvailable(void) { return NO; }
void SGHapticAddonShareSoon(void) {}
void SGHapticAddonExplain(NSString *feature) {}
void SGHapticRelaySendLockArt(void) {}

// No Logos navigation bar in the simulator page harness.
void SGDressPageBar(UIViewController *page) {}
void SGPlacePageBar(UIViewController *page) {}
void SGUndressPageBar(UIViewController *page) {}
BOOL SGHapticEverywhereOffered(void) { return NO; }

// This row-layout harness has no Spotify navigation stack or bottom search dock.
// The tweak target compiles the real search controller and its glass dependencies.
@implementation SGModSearchPage
@end
