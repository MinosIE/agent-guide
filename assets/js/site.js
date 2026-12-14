(function () {
  "use strict";

  var base = window.SITE_BASE || "";
  var NAV = [
    {
      group: "基础认知",
      items: [
        { id: "quickstart", icon: "code-2", label: "代码与环境快速入门", num: "入" },
        { id: "p1", icon: "target", label: "核心概念", num: "01" },
        { id: "p7", icon: "pen-line", label: "提示词与上下文工程", num: "07" },
      ],
    },
    {
      group: "开发实践",
      items: [
        { id: "p2", icon: "refresh-cw", label: "开发全流程", num: "02" },
        { id: "p3", icon: "layers", label: "技术栈与选型", num: "03" },
        { id: "p5", icon: "shield", label: "实战与避坑", num: "05" },
        { id: "p8", icon: "brain", label: "记忆与检索", num: "08" },
        { id: "p9", icon: "wrench", label: "工具调用与多 Agent 协作", num: "09" },
        { id: "p10", icon: "chart-bar", label: "评测与可观测性", num: "10" },
        { id: "p11", icon: "scale", label: "成本、延迟与安全治理", num: "11" },
        { id: "p13", icon: "stethoscope", label: "常见问题与排错", num: "13" },
      ],
    },
    {
      group: "落地案例",
      items: [
        { id: "p12", icon: "flask-conical", label: "生产案例拆解", num: "12" },
      ],
    },
    {
      group: "学习路径",
      items: [
        { id: "p4", icon: "rocket", label: "六个月学习路线", num: "04" },
        { id: "p14", icon: "graduation-cap", label: "学习资料指南", num: "14" },
        { id: "p15", icon: "hammer", label: "实操案例：客服知识助手", num: "15" },
        { id: "p6", icon: "briefcase", label: "职业发展", num: "06" },
      ],
    },
    {
      group: "附录",
      items: [
        { id: "glossary", icon: "book-open", label: "术语表", num: "附" },
      ],
    },
  ];

  function pathOf(id) {
    if (id === "p1") return base + "index.html";
    if (id === "glossary") return base + "chapters/glossary.html";
    return base + "chapters/" + id + ".html";
  }

  function currentId() {
    var file = location.pathname.split("/").pop() || "index.html";
    if (!file || file === "") return "p1";
    var m = file.match(/^(p\d+)\.html$/);
    if (m) return m[1];
    if (file === "glossary.html") return "glossary";
    if (file === "quickstart.html") return "quickstart";
    return "p1";
  }

  function paintIcons() {
    if (window.lucide && window.lucide.createIcons) window.lucide.createIcons();
  }

  function renderSidebar() {
    var active = currentId();
    var html =
      '<div class="logo">' +
      '<div class="logo-mark"><i data-lucide="bot"></i></div>' +
      "<div><h1>Agent 开发指南</h1><p>从入门到精通 · 2026</p></div>" +
      '</div><nav id="nav">';

    NAV.forEach(function (section) {
      html += '<div class="nav-label">' + section.group + "</div>";
      section.items.forEach(function (item) {
        var cls = "nav-item" + (item.id === active ? " active" : "");
        html +=
          '<a class="' +
          cls +
          '" href="' +
          pathOf(item.id) +
          '">' +
          '<span class="icon"><i data-lucide="' +
          item.icon +
          '"></i></span>' +
          item.label +
          '<span class="num">' +
          item.num +
          "</span></a>";
      });
    });
    html += "</nav>";
    html +=
      '<div class="side-actions">' +
      '<button class="side-btn" id="search-btn" type="button"><i data-lucide="search"></i> 搜索全站 <span class="hint">/</span></button>' +
      '<button class="side-btn" id="theme-btn" type="button"><i data-lucide="moon-star"></i> 切换深色 <span class="hint">T</span></button>' +
      "</div>";
    html +=
      '<div class="sidebar-footer">数据来源：行业实践与公开资料<br />更新于 2026.12</div>';

    document.getElementById("sidebar-root").innerHTML = html;
    paintIcons();
  }

  function renderSearch() {
    var html =
      '<div class="overlay" id="overlay" role="dialog" aria-modal="true" aria-label="站内搜索">' +
      '<div class="search-box">' +
      '<div class="search-head"><i data-lucide="search"></i><input id="search-input" type="search" placeholder="搜索章节、概念或关键词…" autocomplete="off" /></div>' +
      '<div class="search-results" id="search-results"></div>' +
      "</div></div>";
    document.getElementById("search-root").innerHTML = html;
    paintIcons();
  }

  function bindTheme() {
    var btn = document.getElementById("theme-btn");
    function syncLabel() {
      var dark = document.documentElement.dataset.theme === "dark";
      btn.innerHTML =
        '<i data-lucide="' +
        (dark ? "sun" : "moon-star") +
        '"></i> ' +
        (dark ? "切换浅色 " : "切换深色 ") +
        '<span class="hint">T</span>';
      paintIcons();
    }
    syncLabel();
    btn.addEventListener("click", function () {
      var dark = document.documentElement.dataset.theme === "dark";
      if (dark) delete document.documentElement.dataset.theme;
      else document.documentElement.dataset.theme = "dark";
      try {
        localStorage.setItem("agent-theme", dark ? "light" : "dark");
      } catch (e) {}
      syncLabel();
    });
  }

  function bindSearch() {
    var overlay = document.getElementById("overlay");
    var input = document.getElementById("search-input");
    var results = document.getElementById("search-results");
    var index = (window.SEARCH_INDEX || []).filter(function (item) {
      return (
        item &&
        ["id", "icon", "title", "summary", "keywords"].every(function (key) {
          return typeof item[key] === "string" && item[key].trim();
        })
      );
    });

    function show(query) {
      var q = (query || "").trim().toLowerCase();
      var list = index.filter(function (item) {
        if (!q) return true;
        return (
          (item.title + " " + item.summary + " " + item.keywords)
            .toLowerCase()
            .indexOf(q) !== -1
        );
      });
      if (!list.length) {
        results.innerHTML =
          '<div class="search-empty">没有匹配结果，换个关键词试试</div>';
        return;
      }
      results.innerHTML = list
        .map(function (item) {
          return (
            '<a class="search-result" href="' +
            pathOf(item.id) +
            '"><b><i data-lucide="' +
            item.icon +
            '"></i> ' +
            item.title +
            "</b><small>" +
            item.summary +
            "</small></a>"
          );
        })
        .join("");
      paintIcons();
    }

    function open() {
      overlay.classList.add("open");
      input.value = "";
      show("");
      input.focus();
    }
    function close() {
      overlay.classList.remove("open");
    }

    document.getElementById("search-btn").addEventListener("click", open);
    input.addEventListener("input", function () {
      show(input.value);
    });
    overlay.addEventListener("click", function (e) {
      if (e.target === overlay) close();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") close();
      var typing =
        document.activeElement === input ||
        document.activeElement.tagName === "TEXTAREA";
      if (!typing && (e.key === "t" || e.key === "T"))
        document.getElementById("theme-btn").click();
      if (e.key === "/" && document.activeElement !== input) {
        e.preventDefault();
        open();
      }
    });
  }

  function injectQuickstartHints() {
    if (currentId() === "quickstart") return;
    var pages = document.querySelectorAll(".page");
    pages.forEach(function (page) {
      if (page.querySelector(".qs-hint")) return;
      var hint = document.createElement("div");
      hint.className = "qs-hint";
      hint.innerHTML =
        '<i data-lucide="code-2"></i><span>代码看不懂？先花 1 分钟看</span>' +
        '<a href="' + base + 'chapters/quickstart.html">代码与环境快速入门 →</a>';
      page.appendChild(hint);
    });
  }

  function bindDocModals() {
    var root = document.getElementById("modal-root");
    if (!root) return;
    root.innerHTML =
      '<div class="modal-overlay" id="doc-overlay" role="dialog" aria-modal="true">' +
      '<div class="modal-panel">' +
      '<div class="modal-head"><h3 id="doc-title"></h3>' +
      '<button class="modal-close" id="doc-close" type="button">关闭</button></div>' +
      '<div class="modal-body" id="doc-body"></div>' +
      "</div></div>";
    var overlay = document.getElementById("doc-overlay");
    var body = document.getElementById("doc-body");
    var title = document.getElementById("doc-title");

    function close() {
      overlay.classList.remove("open");
    }

    document.querySelectorAll("[data-modal]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        var tpl = document.getElementById("tpl-" + btn.getAttribute("data-modal"));
        if (!tpl) return;
        title.textContent = btn.getAttribute("data-modal-title") || "文档";
        body.innerHTML = tpl.innerHTML;
        overlay.classList.add("open");
        body.scrollTop = 0;
        paintIcons();
      });
    });
    document.getElementById("doc-close").addEventListener("click", close);
    overlay.addEventListener("click", function (e) {
      if (e.target === overlay) close();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") close();
    });
  }

  renderSidebar();
  renderSearch();
  bindTheme();
  bindSearch();
  bindDocModals();
  injectQuickstartHints();
  paintIcons();
  if (window.hljs && window.hljs.highlightAll) window.hljs.highlightAll();
})();
