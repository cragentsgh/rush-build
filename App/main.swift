import UIKit
import WebKit
import AVFoundation

final class GameVC: UIViewController, WKScriptMessageHandler {
    private let light = UIImpactFeedbackGenerator(style: .light)
    private let heavy = UINotificationFeedbackGenerator()
    func userContentController(_ c: WKUserContentController, didReceive m: WKScriptMessage) {
        switch m.body as? String {
        case "tap": light.impactOccurred()
        case "ach": heavy.notificationOccurred(.success)
        default: heavy.notificationOccurred(.error)
        }
    }

    override func loadView() {
        let cfg = WKWebViewConfiguration()
        cfg.allowsInlineMediaPlayback = true
        cfg.mediaTypesRequiringUserActionForPlayback = []
        try? AVAudioSession.sharedInstance().setCategory(.ambient)
        let js = "navigator.vibrate=function(){webkit.messageHandlers.haptic.postMessage('hit');return true};document.addEventListener('touchstart',function(){if(localStorage.getItem('colorRush.vib')!=='0')webkit.messageHandlers.haptic.postMessage('tap')},{passive:true});"
        cfg.userContentController.add(self, name: "haptic")
        cfg.userContentController.addUserScript(WKUserScript(source: js, injectionTime: .atDocumentStart, forMainFrameOnly: true))
        let web = WKWebView(frame: .zero, configuration: cfg)
        web.isOpaque = false
        web.backgroundColor = UIColor(red: 7/255, green: 7/255, blue: 15/255, alpha: 1)
        web.scrollView.isScrollEnabled = false
        web.scrollView.bounces = false
        web.scrollView.contentInsetAdjustmentBehavior = .never
        let url = Bundle.main.url(forResource: "index", withExtension: "html")!
        web.loadFileURL(url, allowingReadAccessTo: url.deletingLastPathComponent())
        view = web
        // pause the run when the app leaves the foreground (calls, home swipe, notification centre)
        NotificationCenter.default.addObserver(forName: UIApplication.willResignActiveNotification, object: nil, queue: .main) { _ in
            web.evaluateJavaScript("window.rushPause && window.rushPause()")
        }
    }
    override var prefersStatusBarHidden: Bool { true }
    override var prefersHomeIndicatorAutoHidden: Bool { true }
}

final class AppDelegate: UIResponder, UIApplicationDelegate {
    var window: UIWindow?
    func application(_ app: UIApplication, didFinishLaunchingWithOptions o: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        window = UIWindow(frame: UIScreen.main.bounds)
        window?.rootViewController = GameVC()
        window?.makeKeyAndVisible()
        return true
    }
}

UIApplicationMain(CommandLine.argc, CommandLine.unsafeArgv, nil, NSStringFromClass(AppDelegate.self))
