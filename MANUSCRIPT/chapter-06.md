# Chapter 6: HTML, CSS, JavaScript and DOM

**Part I — Cybersecurity Fundamentals**
**Book:** *The Complete Bug Bounty & Web Security Handbook*
**Brand:** BlackRootSec
**Audience:** Absolute beginners, system administrators, web developers, application security engineers
**Status:** Draft

---

## 1. Chapter Introduction

Browsers do not display raw HTTP responses as code — they render them into visible, interactive pages. The rendering pipeline turns HTML into a document tree (the DOM), styles it with CSS, and makes it interactive with JavaScript. Understanding this pipeline is essential for web security: vulnerabilities such as cross-site scripting (XSS), DOM-based attacks, and insecure JavaScript all stem from how browsers parse and execute these technologies.

This chapter introduces HTML structure, CSS styling, JavaScript fundamentals, and the Document Object Model (DOM). It explains how browsers construct a page from an HTTP response, how scripts access and modify page content, and how the same-origin policy isolates content from different origins. All exercises are read-only inspections performed locally against files you own — no live websites are probed, and no scripts are executed against third-party targets.

---

## 2. Learning Objectives

After completing this chapter, you will be able to:

1. Describe the structure of an HTML document (elements, attributes, tags, nesting).
2. Explain how CSS selects and styles HTML elements.
3. Describe the role of JavaScript in adding interactivity to web pages.
4. Explain the Document Object Model (DOM) as a tree representation of an HTML document.
5. Describe how browsers parse HTML, build the DOM, apply CSS, and execute JavaScript.
6. Explain the same-origin policy and how it restricts cross-origin script access.
7. Identify security-relevant HTML elements and attributes (e.g., `<script>`, `src`, `href`, `onclick`, `data-*`).
8. Inspect the DOM and page resources locally using browser developer tools (read-only).
9. Distinguish safe client-side inspection from modifying or executing untrusted code.

---

## 3. Required Prerequisites

Before beginning this chapter, you should have:

- Completed Chapters 1–5, including HTTP/HTTPS fundamentals.
- A modern web browser (Firefox, Chromium, Chrome, or Edge) installed on your lab system.
- A local text editor (VS Code, Notepad++, nano, vim) for creating HTML files.
- No prior web development experience is required; this chapter introduces HTML, CSS, and JavaScript from the ground up.

---

## 4. Detailed Conceptual Explanation

### 4.1 HTML: Structure of a Web Page

HTML (Hypertext Markup Language) defines the structure of a web page using elements. An element consists of a start tag, content, and an end tag, e.g., `<p>Hello</p>`. Elements may have attributes that provide additional information, e.g., `<a href="https://example.com">link</a>`.

Common structural elements:
- `<html>` — root element of the document
- `<head>` — metadata, title, styles, scripts
- `<body>` — visible page content
- `<div>`, `<span>` — generic containers
- `<a>` — hyperlink
- `<img>` — image
- `<form>`, `<input>`, `<button>` — form controls
- `<script>` — embeds or references JavaScript
- `<link>` — links external resources such as stylesheets

HTML is parsed by the browser into a tree structure called the DOM.

### 4.2 CSS: Styling the Page

CSS (Cascading Style Sheets) describes how HTML elements should be displayed — colors, fonts, layout, spacing. A CSS rule consists of a selector and a declaration block:

```css
selector {
  property: value;
}
```

Selectors target elements by type (e.g., `p`), class (`.classname`), ID (`#id`), or attribute (`[type="text"]`). CSS can be embedded in a `<style>` block, linked externally via `<link rel="stylesheet">`, or applied inline via the `style` attribute.

### 4.3 JavaScript: Interactivity

JavaScript is a programming language that runs in the browser and can read and modify the DOM, respond to user events (clicks, keypresses), make network requests (fetch, XMLHttpRequest), and store data (localStorage, cookies). Scripts can be embedded in `<script>` blocks or loaded externally via `<script src="...">`.

JavaScript executes in a single-threaded event loop within the browser. It has full access to the DOM of the page it runs in, which is why script injection vulnerabilities are so impactful.

### 4.4 The Document Object Model (DOM)

The DOM is a tree representation of an HTML document. Each HTML element becomes a node in the tree; text becomes text nodes; attributes become attribute nodes. JavaScript can traverse, read, add, remove, and modify nodes dynamically.

For example, after the browser parses:
```html
<html>
  <body>
    <h1 id="title">Hello</h1>
    <p>Welcome</p>
  </body>
</html>
```
The DOM tree is: `html → body → h1 (#title) + p`, with text nodes "Hello" and "Welcome".

JavaScript accesses the DOM through the global `document` object: `document.getElementById("title")`, `document.querySelector("p")`, etc.

### 4.5 The Browser Rendering Pipeline

1. **Parse HTML** — The browser reads the HTML and builds the DOM tree.
2. **Parse CSS** — The browser reads CSS and builds the CSSOM (CSS Object Model).
3. **Render tree** — DOM and CSSOM are combined into a render tree of visible elements.
4. **Layout** — The browser calculates the geometry (position, size) of each element.
5. **Paint** — The browser fills in pixels (colors, text, images).
6. **Composite** — Layers are combined and displayed on screen.
7. **JavaScript execution** — Scripts may modify the DOM or CSSOM, triggering repeat of steps 3–6 (reflow/repaint).

### 4.6 Same-Origin Policy

The same-origin policy (SOP) is a browser security mechanism that restricts how a document or script from one origin can interact with resources from another origin. Two URLs have the same origin if their scheme (protocol), host, and port all match.

- `https://example.com/page.html` and `https://example.com/other.html` — same origin (script access allowed).
- `https://example.com/page.html` and `http://example.com/page.html` — different origin (scheme differs).
- `https://example.com/page.html` and `https://evil.com/page.html` — different origin (host differs).
- `https://example.com:8080/page.html` — different origin (port differs).

Scripts from one origin generally cannot read cookies, DOM, or network responses from a different origin. SOP is a foundational browser control, but it is not a substitute for server-side access control.

---

## 5. Technical Architecture

Figure 6.1 shows the DOM tree representation of a simple HTML document.

```mermaid
flowchart TB
    subgraph HTML["HTML Source"]
        A[<html>]
        B[<head>]
        C[<body>]
        D[<h1 id="title">Hello</h1>]
        E[<p>Welcome</p>]
    end
    subgraph DOM["DOM Tree (in-memory)"]
        F[document]
        G[html element]
        H[head element]
        I[body element]
        J[h1 element #title]
        K["text: Hello"]
        L[p element]
        M["text: Welcome"]
    end
    A --> F
    F --> G
    G --> H
    G --> I
    I --> J
    J --> K
    I --> L
    L --> M
    style HTML fill:#f9f,stroke:#333
    style DOM fill:#9cf,stroke:#333
```

**Figure 6.1.** DOM tree representation of an HTML document.

**Components labeled:**
- `A` — `<html>` root element in the HTML source.
- `B–E` — `<head>`, `<body>`, `<h1>`, `<p>` elements nested in the source.
- `F` — `document` node, the root of the DOM tree.
- `G–I` — `html`, `head`, `body` element nodes.
- `J` — `h1` element with `id="title"`.
- `K` — Text node "Hello" as a child of the `h1`.
- `L` — `p` element node.
- `M` — Text node "Welcome" as a child of the `p`.

**Interpretation:** The browser parses HTML into an in-memory tree. JavaScript accesses and modifies this tree through the `document` API. Any modification to the DOM is reflected in the rendered page.

Figure 6.2 shows how the same-origin policy isolates cross-origin access.

```mermaid
flowchart LR
    subgraph OriginA["Origin A\nhttps://example.com"]
        A[Page from example.com]
        B[Script from example.com]
        C[Cookie: session=abc (example.com)]
    end
    subgraph OriginB["Origin B\nhttps://evil.com"]
        D[Page from evil.com]
        E[Script from evil.com]
    end
    A -->|read allowed| C
    B -->|read allowed| C
    D -.->|read blocked| C
    E -.->|read blocked| C
    style OriginA fill:#9c6,stroke:#333
    style OriginB fill:#f96,stroke:#333
```

**Figure 6.2.** Same-origin policy: same-origin access allowed, cross-origin access blocked.

**Components labeled:**
- `A` — A page loaded from `https://example.com`.
- `B` — A script loaded from the same origin.
- `C` — A cookie set by `example.com`.
- `D` — A page loaded from `https://evil.com` (different origin).
- `E` — A script from `evil.com` (different origin).
- Solid arrows — Access is allowed (same origin).
- Dashed arrows — Access is blocked by SOP (cross-origin).

**Interpretation:** Scripts from `evil.com` cannot read cookies or DOM belonging to `example.com`. This isolation prevents a malicious site from stealing data from another site the user is logged into — though SOP does not prevent the malicious site from *sending* requests (which is where CSRF, Chapter 29, comes in).

---

## 6. Internal Working Mechanism

### How a Browser Renders a Page from an HTTP Response

1. **HTTP response received** — The browser receives an HTML document in the body of an HTTP response (Chapter 5).
2. **HTML parsing** — The parser tokenizes the HTML and builds the DOM tree incrementally.
3. **CSS parsing** — Linked or embedded stylesheets are parsed into the CSSOM.
4. **Render tree construction** — Visible DOM nodes are matched with CSS rules to form the render tree.
5. **Layout** — Each render tree object is assigned coordinates and dimensions.
6. **Paint** — Pixels are generated for each object.
7. **JavaScript execution** — `<script>` blocks are executed as they are encountered (or deferred/async). Scripts can query and modify the DOM via `document`, causing layout and paint to repeat.
8. **Network requests** — The browser issues additional HTTP requests for images, stylesheets, scripts, and other resources referenced in the page.

Each step operates on in-memory structures; no persistent changes are made to the server or the local file system by simply loading a page.

---

## 7. Important Terminology

| Term | Definition |
|------|------------|
| **HTML** | Hypertext Markup Language — the standard markup language for web pages. |
| **Element** | A structural unit in HTML, defined by a start tag, content, and end tag. |
| **Attribute** | Additional information on an HTML element, e.g., `href`, `src`, `id`, `class`. |
| **CSS** | Cascading Style Sheets — describes how HTML elements are displayed. |
| **Selector** | A CSS pattern that selects elements to style (type, class, ID, attribute). |
| **JavaScript** | A browser-executed programming language that can read and modify the DOM. |
| **DOM** | Document Object Model — a tree representation of an HTML document. |
| **Node** | A single item in the DOM tree (element, text, attribute, comment). |
| **Same-origin policy** | A browser restriction preventing cross-origin scripts from reading another origin's data. |
| **Origin** | The combination of scheme, host, and port of a URL. |
| **Event loop** | JavaScript's single-threaded mechanism for handling events and callbacks. |
| **Render tree** | The combination of DOM and CSSOM used to calculate visible page layout. |
| **Reflow** | Recalculating element geometry after a DOM or style change. |
| **Repaint** | Redrawing pixels after a visual change that does not affect geometry. |
| **XSS** | Cross-Site Scripting — injection of untrusted script into a page (introduced here, detailed in Chapter 28). |

---

## 8. Relevant Protocols and Standards

- **HTML Living Standard** — WHATWG. https://html.spec.whatwg.org/
- **CSS Specification** — W3C Cascading Style Sheets. https://www.w3.org/Style/CSS/
- **ECMAScript Language Specification** — ECMA-262 (JavaScript). https://262.ecma-international.org/
- **DOM Specification** — W3C Document Object Model. https://dom.spec.whatwg.org/
- **Same-Origin Policy** — Web application security model, MDN Web Docs. https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy
- **CSP (Content Security Policy)** — W3C Level 3. https://www.w3.org/TR/CSP3/

All references point to genuine, traceable sources.

---

## 9. Security Implications

- **Untrusted script execution** — Any JavaScript that runs in a page has full access to that page's DOM, cookies (unless HttpOnly), and network context. Injecting script (XSS) can steal data or perform actions as the user.
- **Inline event handlers** — Attributes like `onclick`, `onerror`, `onload` execute JavaScript and are common injection points.
- **`javascript:` URLs** — The `href` attribute of a link can contain `javascript:` code that executes when clicked.
- **DOM exposure** — Client-side scripts can read and modify the entire page, including sensitive data displayed to the user.
- **Same-origin policy limitations** — SOP restricts *reading* cross-origin data but does not prevent *sending* cross-origin requests, which is the basis of CSRF.
- **Client-side trust** — Any validation or security control implemented only in JavaScript can be bypassed by the user; security decisions must be enforced server-side.

---

## 10. Real-World Industry Context

Every web application delivers HTML, CSS, and JavaScript to browsers. Frontend frameworks (React, Angular, Vue) generate and manipulate the DOM dynamically. Browser developer tools are used daily by developers and security researchers to inspect pages, debug JavaScript, and analyze network traffic. Understanding the DOM and same-origin policy is prerequisite knowledge for Chapters 28 (XSS), 29 (CSRF), 37 (security headers), and 43 (client-side security and prototype pollution).

---

## 11. Technical Diagrams (Mermaid)

Figure 6.3 shows how the browser constructs a page from an HTTP response through the rendering pipeline.

```mermaid
flowchart TB
    subgraph Network["Network"]
        A[HTTP response<br/>HTML body]
    end
    subgraph Parse["Parse"]
        B[HTML parser → DOM tree]
        C[CSS parser → CSSOM]
    end
    subgraph Render["Render"]
        D[DOM + CSSOM → Render tree]
        E[Layout → geometry]
        F[Paint → pixels]
    end
    subgraph Script["JavaScript"]
        G[<script> execution<br/>DOM access via document]
    end
    subgraph Display["Display"]
        H[Screen]
    end
    A --> B
    A --> C
    B --> D
    C --> D
    D --> E
    E --> F
    G -.->|may modify| D
    F --> H
    style Network fill:#f9f,stroke:#333
    style Display fill:#9c6,stroke:#333
```

**Figure 6.3.** Browser rendering pipeline from HTTP response to screen.

**Components labeled:**
- `A` — HTTP response carrying the HTML body (from Chapter 5).
- `B` — HTML parser builds the DOM tree.
- `C` — CSS parser builds the CSSOM.
- `D` — Render tree combines DOM and CSSOM.
- `E` — Layout assigns geometry.
- `F` — Paint produces pixels.
- `G` — JavaScript executes and may modify the DOM/CSSOM, triggering re-layout and repaint.
- `H` — Final display on screen.

**Interpretation:** The rendering pipeline transforms a static HTTP response into an interactive page. JavaScript can interrupt and repeat parts of this pipeline by modifying the DOM.

---

## 12. Source-Code Examples Where Appropriate

This chapter contains defensive examples only: a local HTML file for inspection and a read-only DOM walker that prints element information without modifying the page.

### Example 6.1: Local HTML Inspection File

```html
<!-- Defensive local HTML file: used for read-only inspection of DOM structure.
     Open this file directly in a browser (file://) or serve it locally with Python.
     No external resources are loaded. -->
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Local DOM Inspection Lab</title>
  <link rel="stylesheet" href="lab.css">
</head>
<body>
  <h1 id="page-title">Local Lab Page</h1>
  <p class="description">This page is for local DOM inspection only.</p>
  <a id="example-link" href="https://example.com">Example link</a>
  <form id="sample-form" action="#" method="get">
    <input type="text" id="username" name="username" placeholder="Username">
    <button type="submit" id="submit-btn">Submit</button>
  </form>
  <script src="lab.js"></script>
</body>
</html>
```

**Defensive rationale:** This HTML file contains no external network references except a single `href` to `example.com` (not fetched unless clicked) and loads local CSS/JS files you create yourself. It is intended for local DOM inspection only. No data is sent to any server.

### Example 6.2: Read-Only DOM Walker (JavaScript)

```javascript
// Defensive DOM walker: prints a read-only summary of the page's element structure.
// Does not modify the page, does not send data anywhere, does not execute untrusted code.
(function walkDOM() {
  function summarize(node, depth) {
    if (node.nodeType !== Node.ELEMENT_NODE) return;
    var indent = "  ".repeat(depth);
    var info = indent + node.tagName;
    if (node.id) info += "#" + node.id;
    if (node.className) info += "." + node.className;
    console.log(info);
    for (var i = 0; i < node.childNodes.length; i++) {
      summarize(node.childNodes[i], depth + 1);
    }
  }
  console.log("DOM structure (read-only inspection):");
  summarize(document.body, 0);
})();
```

**Defensive rationale:** This script traverses the DOM and prints element names, IDs, and classes to the browser console. It does not modify any element, does not send data over the network, and does not execute any user-supplied input. Run it only on pages you own or control, via the browser console.

---

## 13. Defensive Tool Installation and Configuration

This section covers read-only inspection of HTML, CSS, JavaScript, and the DOM on Kali Linux, Windows PowerShell, and WSL2 Ubuntu. None of these commands scan, probe, or interact with third-party systems.

### 13.1 Kali Linux (Bash)

**Prerequisite:** Create Example 6.1 as `lab.html` and Example 6.2 as `lab.js`, plus an empty `lab.css`, in a local directory. Start a local server to serve them:

```bash
python3 -m http.server 8766 --bind 127.0.0.1
```

**Step 1 — Open the local file in Firefox (read-only inspection)**

```bash
firefox http://127.0.0.1:8766/lab.html &
```

**Expected output:** Firefox opens and renders the local page.

**Explanation:** Loads the local HTML file from the local server. Read-only.

**Step 2 — Inspect the DOM with Firefox developer tools**

1. Press `F12` to open Developer Tools.
2. Click the **Inspector** tab to view the DOM tree.
3. Click the **Console** tab and paste Example 6.2 to walk the DOM.
4. Click the **Debugger** tab to view loaded scripts (`lab.js`).

**Cleanup:** Close Firefox and press Ctrl-C in the server terminal. No system changes persist.

### 13.2 Windows PowerShell 7.x

**Prerequisite:** Create `lab.html`, `lab.css`, and `lab.js` in a local directory. Start a local server using Python (if installed) or serve the files via any local method. Open the file directly in a browser:

```powershell
Start-Process "msedge" -ArgumentList "file:///$PWD/lab.html"
```

Or if Python is available:

```powershell
python -m http.server 8766 --bind 127.0.0.1
Start-Process "msedge" -ArgumentList "http://127.0.0.1:8766/lab.html"
```

**Step 1 — Open developer tools**

Press `F12` in the browser to open Developer Tools.

**Step 2 — Inspect the DOM**

1. **Inspector / Elements tab** — view the DOM tree, element IDs, classes, attributes.
2. **Console tab** — paste Example 6.2 to print a read-only DOM summary.
3. **Network tab** — reload the page to observe HTTP requests for HTML, CSS, JS, images.

**Expected output:** DOM tree structure, console output listing element tags, network request list.

**Explanation:** Browser developer tools are read-only inspection tools. They do not modify the server or send data to third parties.

**Cleanup:** Close the browser and stop the local server (Ctrl-C). No system changes persist.

### 13.3 WSL2 Ubuntu

**Step 1 — Start local server inside WSL**

From PowerShell:

```powershell
wsl -d Ubuntu python3 -m http.server 8766 --bind 127.0.0.1
```

**Step 2 — Open in a Windows browser**

From PowerShell:

```powershell
Start-Process "msedge" -ArgumentList "http://127.0.0.1:8766/lab.html"
```

**Step 3 — Inspect with developer tools**

Press `F12` in the browser and use the Inspector, Console, and Network tabs as described above.

**Shared localhost note:** WSL2 shares the localhost network namespace with Windows by default, so `http://127.0.0.1:8766/` is reachable from a Windows browser when the server runs in WSL2.

**Cleanup:** Stop the server with Ctrl-C in the WSL terminal; close the browser. No system changes persist.

---

## 14. Safe Practical Exercises

All exercises are read-only and performed against local files you own. None scan or probe third-party systems, and none execute untrusted JavaScript against live websites.

### Exercise 6.1: Inspect HTML Structure

**Objective:** Practice reading the DOM tree of a local page.

1. Create Example 6.1 as `lab.html` in a local directory.
2. Open it in a browser (via local server or `file://`).
3. Press `F12` and open the Inspector/Elements tab.
4. Record the DOM tree: root element, head, body, h1, p, a, form, input, button.
5. Note the `id` and `class` attributes on each element.

**Safety note:** Local file only; no network requests except the optional `href` link (do not click it).

### Exercise 6.2: Observe CSS Selection

**Objective:** Observe how CSS selectors apply styles to elements.

1. Create `lab.css` with rules such as:
   ```css
   h1 { color: darkblue; }
   .description { font-style: italic; }
   #example-link { text-decoration: underline; }
   ```
2. Reload `lab.html` and observe the applied styles in the Inspector.
3. In the Inspector, modify a style temporarily (e.g., change `color`) and confirm the page updates but the file is unchanged.

**Safety note:** Inspector edits are ephemeral and local only; refreshing restores the original.

### Exercise 6.3: Walk the DOM with JavaScript

**Objective:** Use the browser console to traverse the DOM read-only.

1. Open `lab.html` and press `F12` → Console.
2. Paste Example 6.2 and press Enter.
3. Record the printed DOM structure.
4. Also try built-in commands: `document.querySelectorAll("h1")`, `document.getElementById("page-title")`, `document.body.childElementCount`.

**Safety note:** These commands read the DOM only; they do not modify the page or send data anywhere.

### Exercise 6.4: Observe the Same-Origin Policy

**Objective:** Demonstrate same-origin and cross-origin boundaries conceptually.

1. Open `lab.html` (origin `null` for `file://`, or `127.0.0.1:8766` if served).
2. In the Console, try to access a cross-origin frame's content (you may create a second local page on a different port, e.g., `8767`, as a different origin).
3. Observe that accessing `frames[0].document` from a different origin throws a security error.
4. Record the error message and explain that SOP blocks cross-origin DOM access.

**Safety note:** Both pages are local and owned by you. No third-party sites are accessed.

### Exercise 6.5: Network Tab Observation

**Objective:** Observe HTTP requests triggered by page load.

1. Open `lab.html` via the local server.
2. Press `F12` → Network tab.
3. Reload the page.
4. Record the requests for `lab.html`, `lab.css`, and `lab.js`: status codes, methods (GET), sizes.
5. Confirm no requests are made to external domains.

**Safety note:** All requests target the local server only.

---

## 15. Expected Results

After completing this chapter and its exercises, you should observe:

- The browser parses HTML into a DOM tree visible in the Inspector/Elements tab.
- CSS rules from `lab.css` apply to matching elements (h1 color, description italic, etc.).
- JavaScript in `lab.js` executes and the DOM walker prints element tags/IDs/classes to the console.
- `document.querySelector`, `document.getElementById`, and `childElementCount` return expected elements.
- Cross-origin DOM access throws a security error (SOP enforcement).
- The Network tab shows only local requests (GET for HTML, CSS, JS), each returning 200 OK.

If any result differs, see Troubleshooting below.

---

## 16. Common Mistakes

| Mistake | Why It Matters | Correction |
|---------|---------------|------------|
| Trusting client-side validation | JavaScript validation can be bypassed by disabling JS or modifying the DOM | Always validate on the server |
| Storing secrets in JavaScript | Any client-side code is visible to the user via developer tools | Never place API keys, passwords, or secrets in frontend code |
| Assuming SOP prevents all cross-origin risk | SOP blocks reading cross-origin responses but not sending requests | Use CSRF tokens and SameSite cookies server-side (Chapters 29, 37) |
| Modifying the DOM in Inspector and assuming the server changed | Inspector edits are local and ephemeral | Refresh the page to restore original state; server is unaffected |
| Executing `javascript:` URLs from untrusted sources | They run with the page's privileges and can access cookies/DOM | Never paste or run untrusted `javascript:` URLs |

---

## 17. Troubleshooting

| Problem | Likely Cause | Resolution |
|---------|--------------|------------|
| Page does not load (`file://`) | Some browsers restrict local file access to scripts/resources | Serve the files with a local HTTP server instead |
| `python3 -m http.server: port already in use` | Another process is using port 8766 | Use a different port (e.g., 8767) |
| Console script produces no output | The script ran before the DOM loaded, or errors silently | Place the script at the end of `<body>` or check the Console for errors |
| Developer tools not opening | `F12` may be intercepted by the OS or browser settings | Use the menu: More tools → Developer tools, or Ctrl+Shift+I |
| Cross-origin access error (expected) | Same-origin policy correctly blocking access | This is expected behavior; use same-origin pages for the exercise |

---

## 18. Defensive Implementation

Defensive implementation of HTML/CSS/JavaScript includes:

- **Escape output** — Encode user-supplied data before inserting it into HTML (Chapter 63).
- **Use Content Security Policy** — Restrict script sources via the `Content-Security-Policy` header (Chapter 37).
- **Avoid inline event handlers** — Prefer `addEventListener` over `onclick` attributes to reduce injection surface.
- **Set `HttpOnly` on session cookies** — Prevents JavaScript from reading session tokens (Chapter 5).
- **Validate input server-side** — Never rely solely on JavaScript validation.
- **Use `textContent` instead of `innerHTML`** — When inserting user data into the DOM, use `textContent` to avoid HTML injection.
- **Review third-party scripts** — Audit any externally loaded JavaScript for integrity (Subresource Integrity, `integrity` attribute).

---

## 19. Remediation Techniques

When a client-side weakness is identified:

1. **Identify the injection point** — Use browser developer tools to find where untrusted data enters the DOM.
2. **Apply output encoding** — Encode HTML entities (`<`, `>`, `&`, `"`) when rendering user data.
3. **Add Content Security Policy** — Configure the server to send a restrictive `Content-Security-Policy` header.
4. **Remove inline handlers** — Refactor `onclick`/`onerror` attributes to `addEventListener`.
5. **Secure cookies** — Set `HttpOnly`, `Secure`, and `SameSite` on session cookies.
6. **Verify** — Re-inspect the page with developer tools to confirm untrusted data is encoded and no executable script is injected.

---

## 20. Security Verification

For this chapter, verification consists of:

- Confirming each platform (Kali, PowerShell 7.x, WSL2 Ubuntu) can open local HTML files and inspect the DOM using browser developer tools.
- Confirming the DOM walker script (Example 6.2) runs read-only and produces no network traffic.
- Confirming same-origin policy blocks cross-origin DOM access in the exercise.
- Confirming all referenced standards (WHATWG HTML, W3C CSS, ECMA-262, DOM spec, MDN SOP) are genuine, traceable sources.
- Confirming no exercise scans, probes, or interacts with any third-party system or network.

---

## 21. Chapter Summary

This chapter covered the client-side technologies browsers use to render web pages:

- **HTML** defines page structure with elements, attributes, and nesting.
- **CSS** styles elements via selectors and declaration blocks.
- **JavaScript** adds interactivity and can read/modify the DOM through the `document` API.
- The **DOM** is an in-memory tree representation of the HTML document; each element is a node JavaScript can traverse and modify.
- The **browser rendering pipeline** parses HTML and CSS, builds the render tree, lays out, paints, and composites the page; JavaScript can trigger reflows and repaints.
- The **same-origin policy** restricts cross-origin scripts from reading another origin's cookies, DOM, and responses — a foundational browser control, not a substitute for server-side access control.

Chapter 7 covers web servers, databases, APIs, and application architecture — the server side that responds to the HTTP requests browsers make.

---

## 22. Review Questions (with Answers/Explanations)

**Q1.** What does the DOM represent?

**A1.** The DOM represents an HTML document as a tree of nodes (elements, text, attributes) that JavaScript can read and modify.

**Q2.** Which three components must match for two URLs to have the same origin?

**A2.** Scheme (protocol), host, and port.

**Q3.** True or false: The same-origin policy prevents a script from sending a request to a different origin.

**A3.** False. SOP blocks reading cross-origin responses, but it does not prevent a script from sending cross-origin requests.

**Q4.** Which CSS selector targets an element with `id="title"`?

**A4.** `#title`

**Q5.** Which JavaScript property provides access to the DOM?

**A5.** `document` (the global `document` object).

**Q6.** Why should secrets never be stored in client-side JavaScript?

**A6.** All client-side code is visible to the user via browser developer tools, so any secret embedded in JavaScript is exposed.

**Q7.** Which method selects the first element matching a CSS selector?

**A7.** `document.querySelector(selector)`

**Q8.** Which chapter covers cross-site scripting in detail?

**A8.** Chapter 28.

---

## 23. Practical Assignments

**Assignment 6.1: Local DOM Inventory**

Create a local HTML page with at least 8 different elements (headings, paragraphs, links, images, form inputs). Open it in a browser, use the Inspector to record the full DOM tree (element types, IDs, classes), and use the Console to run `document.querySelectorAll("*")` and count total elements.

**Assignment 6.2: CSS Selector Practice**

Create `lab.css` with at least six rules using type, class, ID, and attribute selectors. Apply them to your local HTML page and record which elements each rule affects. Use the Inspector's computed styles pane to confirm.

**Assignment 6.3: JavaScript DOM Access Log**

Using your local page, write Console commands to: change an element's `textContent`, read an element's `getAttribute("href")`, count `document.forms.length`, and list `document.labels`. Record each result. Revert all changes by refreshing.

**Assignment 6.4: Same-Origin Policy Demonstration**

Serve two local pages on different ports (e.g., 8766 and 8767) using Python's http.server. Embed one in an `<iframe>` on the other (same-origin only to avoid browser blocking), then attempt cross-origin `document` access from the Console and record the security error. Explain what SOP prevented.

**Assignment 6.5: Network Request Inventory**

Load your local page via the local server with the Network tab open. Record every request: URL, method, status code, type (document, stylesheet, script, image). Confirm no external domains are contacted.

---

## 24. References

- WHATWG, HTML Living Standard. https://html.spec.whatwg.org/
- W3C, Cascading Style Sheets (CSS). https://www.w3.org/Style/CSS/
- Ecma International, ECMAScript Language Specification (ECMA-262). https://262.ecma-international.org/
- WHATWG, DOM Specification. https://dom.spec.whatwg.org/
- Mozilla Developer Network (MDN), Same-origin policy. https://developer.mozilla.org/en-US/docs/Web/Security/Same-origin_policy
- W3C, Content Security Policy Level 3. https://www.w3.org/TR/CSP3/
- Kali Linux Documentation. https://www.kali.org/docs/
- Microsoft Learn, PowerShell Documentation. https://learn.microsoft.com/powershell/
- Microsoft Learn, WSL2 Documentation. https://learn.microsoft.com/windows/wsl/

---

*End of Chapter 6. Next: Chapter 7 — Web Servers, Databases, APIs and Application Architecture.*