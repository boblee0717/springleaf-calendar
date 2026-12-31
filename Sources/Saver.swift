import ScreenSaver

@objc(SpringLeafSaverView)
final class SpringLeafSaverView: ScreenSaverView {
    private var book: Almanac?
    private var press: Press?
    private var shownDay = ""
    private var pendingArt: String?
    private var nextCheck = Date.distantPast

    private func resolve(_ leaf: Leaf, in gallery: ArtStore) {
        let name = leaf.artwork
        guard name != pendingArt else { return }
        pendingArt = nil
        nextCheck = .distantFuture
        guard !gallery.isAvailable(name) else { return }
        pendingArt = name
        gallery.request(name) { [weak self] fetched in
            guard let self, self.pendingArt == name else { return }
            self.pendingArt = nil
            guard self.book?.page().artwork == name else { return }
            if fetched { self.needsDisplay = true }
            else { self.nextCheck = Date().addingTimeInterval(60) }
        }
    }
    private var step = 0
    private var lastChange = Date.distantPast

    override init?(frame: NSRect, isPreview: Bool) {
        super.init(frame: frame, isPreview: isPreview)
        prepare()
    }

    required init?(coder: NSCoder) {
        super.init(coder: coder)
        prepare()
    }

    private func prepare() {
        animationTimeInterval = 1
        if let root = Bundle(for: SpringLeafSaverView.self).resourceURL {
            do {
                let pages = try Almanac(root: root, selection: ThemeStore.read())
                self.book = pages
                press = Press(pages)
            } catch { NSLog("朝夕画历 %@", error.localizedDescription) }
        }
    }

    override func startAnimation() {
        if book?.selection != ThemeStore.read() { prepare() }
        super.startAnimation()
        lastChange = Date()
        needsDisplay = true
    }

    override func animateOneFrame() {
        let now = Date()
        let seconds = now.timeIntervalSince(lastChange)
        if !isPreview && (seconds >= 25 || seconds < 0) {
            step = (step + 1) % 16
            lastChange = now
            needsDisplay = true
        }
        if book?.selection != ThemeStore.read() {
            if let root = book?.root, let pages = try? Almanac(root: root, selection: ThemeStore.read()) {
                book = pages
                needsDisplay = true
            }
        }
        if let day = book?.page(now).key, day != shownDay || now >= nextCheck {
            needsDisplay = true
        }
    }

    override func draw(_ dirtyRect: NSRect) {
        guard let cg = NSGraphicsContext.current?.cgContext,
              let book, let press else { super.draw(dirtyRect); return }
        let leaf = book.page()
        do {
            try press.printPage(leaf, in: cg, size: bounds.size, saverStep: step)
            shownDay = leaf.key
            resolve(leaf, in: book.gallery)
        } catch {
            super.draw(dirtyRect)
            NSLog("朝夕画历 %@", error.localizedDescription)
        }
    }
}
