package com.sentify.app

import android.animation.ObjectAnimator
import android.animation.ValueAnimator
import android.annotation.SuppressLint
import android.content.Intent
import android.graphics.Bitmap
import android.net.Uri
import android.os.Bundle
import android.os.Handler
import android.os.Looper
import android.os.Message
import android.view.View
import android.view.animation.AccelerateDecelerateInterpolator
import android.webkit.WebChromeClient
import android.webkit.WebResourceError
import android.webkit.WebResourceRequest
import android.webkit.WebSettings
import android.webkit.WebView
import android.webkit.WebViewClient
import android.widget.Button
import android.widget.LinearLayout
import android.widget.ProgressBar
import android.widget.TextView
import androidx.activity.OnBackPressedCallback
import androidx.appcompat.app.AppCompatActivity
import androidx.swiperefreshlayout.widget.SwipeRefreshLayout

class MainActivity : AppCompatActivity() {

    private lateinit var swipeRefresh: SwipeRefreshLayout
    private lateinit var webView: WebView
    private lateinit var progressBar: ProgressBar
    private lateinit var errorView: LinearLayout
    private lateinit var skeletonOverlay: LinearLayout
    private lateinit var skeletonPulseGroup: LinearLayout
    private lateinit var loadingStatusText: TextView

    private var shimmerAnimator: ObjectAnimator? = null
    private val mainHandler = Handler(Looper.getMainLooper())
    private var skeletonHidden = false
    private var mountCheckCount = 0

    private val appUrl = "https://sentify-1qxm.onrender.com/"
    private val appHost = "sentify-1qxm.onrender.com"

    private val wakingRunnable = Runnable {
        if (!skeletonHidden) {
            loadingStatusText.setText(R.string.loading_waking)
        }
    }

    private fun showSkeleton() {
        skeletonHidden = false
        mountCheckCount = 0
        loadingStatusText.setText(R.string.loading_status)
        skeletonOverlay.animate().cancel()
        skeletonOverlay.alpha = 1f
        skeletonOverlay.visibility = View.VISIBLE

        if (shimmerAnimator == null) {
            shimmerAnimator = ObjectAnimator.ofFloat(skeletonPulseGroup, "alpha", 0.38f, 1.0f).apply {
                duration = 800L
                repeatMode = ValueAnimator.REVERSE
                repeatCount = ValueAnimator.INFINITE
                interpolator = AccelerateDecelerateInterpolator()
            }
        }
        if (shimmerAnimator?.isRunning != true) {
            shimmerAnimator?.start()
        }
        mainHandler.removeCallbacks(wakingRunnable)
        mainHandler.postDelayed(wakingRunnable, 4500L)
    }

    private fun hideSkeleton() {
        if (skeletonHidden) return
        skeletonHidden = true
        mainHandler.removeCallbacks(wakingRunnable)
        shimmerAnimator?.cancel()
        skeletonOverlay.animate()
            .alpha(0f)
            .setDuration(280L)
            .withEndAction {
                skeletonOverlay.visibility = View.GONE
            }
            .start()
    }

    private fun waitForStreamlitMount() {
        if (skeletonHidden) return
        mountCheckCount += 1
        webView.evaluateJavascript(
            "(function(){var m=document.querySelector('[data-testid=\"stMain\"],[data-testid=\"stAppViewContainer\"]');return m&&m.children&&m.children.length>0?'1':'0';})()"
        ) { value ->
            if (skeletonHidden) return@evaluateJavascript
            if (value == "\"1\"" || mountCheckCount >= 24) {
                hideSkeleton()
            } else {
                mainHandler.postDelayed({ waitForStreamlitMount() }, 250L)
            }
        }
    }

    private fun isInternalHost(host: String): Boolean {
        return host == appHost || host.endsWith(".onrender.com")
    }

    private fun openExternal(uri: Uri): Boolean {
        return try {
            val intent = Intent(Intent.ACTION_VIEW, uri).apply {
                addFlags(Intent.FLAG_ACTIVITY_NEW_TASK)
            }
            startActivity(intent)
            true
        } catch (_: Exception) {
            false
        }
    }

    @SuppressLint("SetJavaScriptEnabled")
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContentView(R.layout.activity_main)

        swipeRefresh = findViewById(R.id.swipeRefresh)
        webView = findViewById(R.id.webView)
        progressBar = findViewById(R.id.progressBar)
        errorView = findViewById(R.id.errorView)
        skeletonOverlay = findViewById(R.id.skeletonOverlay)
        skeletonPulseGroup = findViewById(R.id.skeletonPulseGroup)
        loadingStatusText = findViewById(R.id.loadingStatusText)
        val retryButton: Button = findViewById(R.id.retryButton)

        swipeRefresh.setColorSchemeResources(R.color.sentify_teal, R.color.sentify_navy)
        swipeRefresh.setOnChildScrollUpCallback { _, _ -> webView.scrollY > 0 }
        swipeRefresh.setOnRefreshListener {
            showSkeleton()
            webView.clearCache(true)
            webView.reload()
        }

        retryButton.setOnClickListener {
            errorView.visibility = View.GONE
            webView.visibility = View.VISIBLE
            showSkeleton()
            webView.clearCache(true)
            webView.loadUrl(appUrl)
        }

        webView.settings.apply {
            javaScriptEnabled = true
            domStorageEnabled = true
            databaseEnabled = true
            useWideViewPort = true
            loadWithOverviewMode = true
            // Always fetch fresh HTML/CSS/JS from server so updates appear right away.
            cacheMode = WebSettings.LOAD_NO_CACHE
            mixedContentMode = WebSettings.MIXED_CONTENT_NEVER_ALLOW
            setSupportZoom(false)
            builtInZoomControls = false
            displayZoomControls = false
            javaScriptCanOpenWindowsAutomatically = true
            setSupportMultipleWindows(true)
        }

        // Route all file/APK downloads directly to the phone's browser / download manager.
        webView.setDownloadListener { url, _, _, _, _ ->
            if (!url.isNullOrBlank()) {
                openExternal(Uri.parse(url))
            }
        }

        webView.webChromeClient = object : WebChromeClient() {
            override fun onProgressChanged(view: WebView?, newProgress: Int) {
                progressBar.progress = newProgress
                progressBar.visibility = if (!skeletonHidden || newProgress !in 1..99) View.GONE else View.VISIBLE
                if (newProgress >= 100) {
                    swipeRefresh.isRefreshing = false
                }
            }

            // Intercept target="_blank" and window.open() links and launch them externally.
            override fun onCreateWindow(
                view: WebView?,
                isDialog: Boolean,
                isUserGesture: Boolean,
                resultMsg: Message?
            ): Boolean {
                val href = view?.handler?.obtainMessage()
                if (href != null) {
                    view.requestFocusNodeHref(href)
                    val tappedUrl = href.data?.getString("url")
                    if (!tappedUrl.isNullOrBlank()) {
                        val uri = Uri.parse(tappedUrl)
                        if (!isInternalHost(uri.host.orEmpty())) {
                            openExternal(uri)
                            return false
                        }
                    }
                }
                val tempWebView = WebView(this@MainActivity).apply {
                    webViewClient = object : WebViewClient() {
                        override fun shouldOverrideUrlLoading(
                            v: WebView?,
                            request: WebResourceRequest?
                        ): Boolean {
                            val uri = request?.url ?: return true
                            if (isInternalHost(uri.host.orEmpty())) {
                                webView.loadUrl(uri.toString())
                            } else {
                                openExternal(uri)
                            }
                            v?.destroy()
                            return true
                        }
                    }
                }
                val transport = resultMsg?.obj as? WebView.WebViewTransport ?: return false
                transport.webView = tempWebView
                resultMsg.sendToTarget()
                return true
            }
        }

        webView.webViewClient = object : WebViewClient() {
            override fun onPageStarted(view: WebView?, url: String?, favicon: Bitmap?) {
                errorView.visibility = View.GONE
                webView.visibility = View.VISIBLE
            }

            override fun onPageFinished(view: WebView?, url: String?) {
                swipeRefresh.isRefreshing = false
                waitForStreamlitMount()
            }

            override fun shouldOverrideUrlLoading(
                view: WebView?,
                request: WebResourceRequest?
            ): Boolean {
                val uri = request?.url ?: return false
                val host = uri.host.orEmpty()
                if (isInternalHost(host) && !uri.path.orEmpty().endsWith(".apk", ignoreCase = true)) {
                    return false
                }
                return openExternal(uri)
            }

            override fun onReceivedError(
                view: WebView?,
                request: WebResourceRequest?,
                error: WebResourceError?
            ) {
                if (request?.isForMainFrame == true) {
                    swipeRefresh.isRefreshing = false
                    hideSkeleton()
                    webView.visibility = View.GONE
                    errorView.visibility = View.VISIBLE
                    progressBar.visibility = View.GONE
                }
            }
        }

        onBackPressedDispatcher.addCallback(this, object : OnBackPressedCallback(true) {
            override fun handleOnBackPressed() {
                if (webView.canGoBack()) {
                    webView.goBack()
                } else {
                    finish()
                }
            }
        })

        showSkeleton()
        if (savedInstanceState == null) {
            webView.clearCache(true)
            webView.loadUrl(appUrl)
        } else {
            webView.restoreState(savedInstanceState)
            waitForStreamlitMount()
        }
    }

    override fun onSaveInstanceState(outState: Bundle) {
        super.onSaveInstanceState(outState)
        webView.saveState(outState)
    }

    override fun onDestroy() {
        mainHandler.removeCallbacksAndMessages(null)
        shimmerAnimator?.cancel()
        webView.destroy()
        super.onDestroy()
    }
}
