// Exercise the actual language tables and the Mod-only fallback in a fresh process per locale.
#import <Foundation/Foundation.h>
#import "Core/SGLanguage.h"
#import "Core/SGL10n.h"
#import "Core/SGPrefs.h"

static NSString *chosen;
NSString *SGString(NSString *key) { return [key isEqualToString:SGKeyLanguage] ? chosen : nil; }

int main(int argc, const char **argv) {
    @autoreleasepool {
        if (argc != 3) return 2;
        chosen = @(argv[1]);
        BOOL hans = [chosen isEqualToString:@"zh-Hans"];
        if (SGUseSimplifiedChinese() != hans || ![SGL(@"Lyrics") isEqualToString:@(argv[2])]) return 3;
        NSString *expected = hans ? @"翻译来源" : @"Translated by";
        if (![SGT(@"Translated by") isEqualToString:expected] || ![SGL(@"Translated by") isEqualToString:expected]) return 4;
        if (![SGT(@"Lyrics") isEqualToString:@(argv[2])]) return 7;
        if (SGL(nil) || SGT(nil) || ![SGL(@"unknown-key") isEqualToString:@"unknown-key"]) return 5;
        if (hans && ![[NSString stringWithFormat:SGL(@"After %.0f s"), 5.0] isEqualToString:@"5 秒后"]) return 6;
        NSLog(@"PASS %@ / %@ / %@", chosen, SGL(@"Lyrics"), SGL(@"Translated by"));
    }
    return 0;
}
