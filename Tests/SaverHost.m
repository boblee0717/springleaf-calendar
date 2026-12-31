#import <AppKit/AppKit.h>
#import <ScreenSaver/ScreenSaver.h>

static int fail(NSString *message) {
    fprintf(stderr, "SaverHost: %s\n", message.UTF8String);
    return 1;
}

int main(void) {
    @autoreleasepool {
        NSArray<NSString *> *args = NSProcessInfo.processInfo.arguments;
        NSUInteger argc = args.count;
        if (argc != 3 && argc != 5)
            return fail(@"usage: SaverHost module.saver first-frame.png [width height]");
        NSInteger width = argc == 5 ? args[3].integerValue : 1440;
        NSInteger height = argc == 5 ? args[4].integerValue : 900;
        if (width < 1 || height < 1 || width > 8192 || height > 8192)
            return fail(@"invalid dimensions");

        NSError *error = nil;
        NSBundle *module = [NSBundle bundleWithURL:[NSURL fileURLWithPath:args[1]]];
        if (![module loadAndReturnError:&error])
            return fail(error.localizedDescription ?: @"invalid bundle");
        Class cls = module.principalClass;
        if (![cls isSubclassOfClass:ScreenSaverView.class] ||
            ![NSStringFromClass(cls) isEqualToString:@"SpringLeafSaverView"])
            return fail(@"unexpected or missing NSPrincipalClass");
        NSRect rect = NSMakeRect(0, 0, width, height);
        ScreenSaverView *view = [[cls alloc] initWithFrame:rect isPreview:NO];
        if (!view) return fail(@"view initialization failed");

        // The host can ask for a frame before starting the animation timer.
        NSBitmapImageRep *frame = [[NSBitmapImageRep alloc]
            initWithBitmapDataPlanes:NULL pixelsWide:width pixelsHigh:height
            bitsPerSample:8 samplesPerPixel:4 hasAlpha:YES isPlanar:NO
            colorSpaceName:NSDeviceRGBColorSpace bitmapFormat:0 bytesPerRow:0 bitsPerPixel:32];
        NSGraphicsContext *context = [NSGraphicsContext graphicsContextWithBitmapImageRep:frame];
        if (!context || !frame.bitmapData) return fail(@"bitmap allocation failed");
        memset(frame.bitmapData, 0, frame.bytesPerRow * height);
        [NSGraphicsContext saveGraphicsState];
        NSGraphicsContext.currentContext = context;
        if (view.isFlipped) {
            NSAffineTransform *flip = [NSAffineTransform transform];
            [flip translateXBy:0 yBy:height];
            [flip scaleXBy:1 yBy:-1];
            [flip concat];
        }
        [view drawRect:rect];
        [NSGraphicsContext restoreGraphicsState];

        // A near-uniform image (including a blank view) must fail even if PNG encoding works.
        double sum = 0, squares = 0;
        for (NSInteger y = 0; y < height; ++y) {
            const unsigned char *p = frame.bitmapData + y * frame.bytesPerRow;
            for (NSInteger x = 0; x < width; ++x, p += 4) {
                double luma = (p[0] + 2 * p[1] + p[2]) * 0.25;
                sum += luma;
                squares += luma * luma;
            }
        }
        double count = width * height, mean = sum / count;
        double variance = squares / count - mean * mean;
        if (mean < 5 || variance < 64) return fail(@"first frame is blank or lacks contrast");
        NSData *png = [frame representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
        if (!png.length || ![png writeToFile:args[2] options:NSDataWritingAtomic error:&error])
            return fail(error.localizedDescription ?: @"PNG encoding failed");

        [view startAnimation];
        if (!view.isAnimating) return fail(@"animation did not start");
        [view animateOneFrame];
        [view stopAnimation];
        if (view.isAnimating) return fail(@"animation did not stop");
        printf("PASS %s %ldx%ld mean=%.1f variance=%.1f bytes=%lu start/step/stop\n",
               NSStringFromClass(cls).UTF8String, (long)width, (long)height,
               mean, variance, (unsigned long)png.length);
        return 0;
    }
}
