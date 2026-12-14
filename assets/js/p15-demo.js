/* p15 三端闭环演示：浏览器内模拟 dispatch 链路，与 examples/customer-agent/ 对齐。 */
(function () {
  function byId(id) { return document.getElementById(id); }  // 取节点：缺失时返回 null
  var chat = byId("demo-chat");  // 对话区
  var compose = byId("demo-compose");  // 输入框所在表单
  var escalate = byId("demo-escalate");  // 人工接管按钮
  var docs = byId("demo-docs");  // 文档列表
  var autoplayBtn = byId("demo-autoplay");  // 一键演示按钮
  if (!chat || !compose || !escalate || !docs || !autoplayBtn) return;  // 任一节点缺失就不初始化

  var state = {
    docs: [
      { id: "policy-v3", text: "7 天内可无理由退款", version: "2026-01", online: true },
      { id: "ship-v1", text: "同城次日达", version: "2026-03", online: true }
    ],
    orders: { A100: { status: "refunded", owner: "u1" } },
    traces: [],
    step: "new",
    session: 0
  };
  var statusText = { refunded: "已退款", paid: "已支付", shipped: "已发货" };
  var stepEls = document.querySelectorAll("[data-step]");
  var statusEl = document.getElementById("demo-status");
  var playing = false;

  function setStep(n, msg) {
    stepEls.forEach(function (el) {
      if (Number(el.getAttribute("data-step")) === n) el.classList.add("active");
      else el.classList.remove("active");
    });
    if (msg && statusEl) statusEl.textContent = msg;
  }

  function activateRole(role) {
    var tab = document.querySelector('[data-demorole="' + role + '"]');
    if (tab) tab.click();
  }

  function tid() {
    state.session += 1;
    return "tr-" + state.session;
  }

  function span(step, trace_id, extra) {
    var row = { step: step, trace_id: trace_id };
    if (extra) {
      for (var k in extra) row[k] = extra[k];
    }
    state.traces.push(row);
    renderTraces();
  }

  function route(q) {
    if (q.indexOf("人工") >= 0 || q.indexOf("取消") >= 0) return "human";
    if (q.indexOf("订单") >= 0 || q.indexOf("查") >= 0) return "order";
    return "knowledge";
  }

  function retrieve(q) {
    var hits = [];
    for (var i = 0; i < state.docs.length; i++) {
      var d = state.docs[i];
      if (!d.online) continue;
      var score = 0;
      for (var j = 0; j < q.length; j++) {
        if (d.text.indexOf(q.charAt(j)) >= 0) score++;
      }
      if (score / Math.max(q.length, 1) >= 0.3) hits.push(d);
    }
    return hits;
  }

  function reply(answer, code, sources, id) {
    return { answer: answer, code: code, sources: sources || [], trace_id: id };
  }

  function handleOrderId(q, id) {
    var order = state.orders[q];
    state.step = "new";
    if (!order) {
      span("tool", id, { code: "E_NOT_FOUND" });
      return reply("未找到订单", "E_NOT_FOUND", [], id);
    }
    span("tool", id, { code: "OK" });
    return reply("订单状态：" + (statusText[order.status] || order.status), "OK", [q], id);
  }

  function dispatch(q) {
    var id = tid();
    if (!q || !q.trim()) {
      span("validate", id, { code: "E_EMPTY" });
      return reply("问题不能为空", "E_EMPTY", [], id);
    }
    span("validate", id, { ok: true });
    if (state.step === "ask_id") {
      if (q.indexOf("人工") >= 0 || q.indexOf("取消") >= 0) {
        state.step = "escalated";
        span("route", id, { intent: "human" });
        return reply("已转人工，请稍候", "E_ESCALATED", [], id);
      }
      return handleOrderId(q.trim(), id);
    }
    var intent = route(q);
    span("route", id, { intent: intent });
    if (intent === "human") {
      state.step = "escalated";
      span("respond", id, { code: "E_ESCALATED" });
      return reply("已转人工，请稍候", "E_ESCALATED", [], id);
    }
    if (intent === "order") {
      state.step = "ask_id";
      span("tool", id, { code: "E_NEED_PARAM" });
      return reply("请提供订单号（试试 A100）", "E_NEED_PARAM", [], id);
    }
    var hits = retrieve(q);
    if (!hits.length) {
      span("retrieve", id, { code: "E_NO_SOURCE" });
      return reply("资料不足，不确定，请转人工", "E_NO_SOURCE", [], id);
    }
    var text = [], sources = [];
    for (var i = 0; i < hits.length; i++) {
      text.push(hits[i].text);
      sources.push(hits[i].id + "@" + hits[i].version);
    }
    span("retrieve", id, { code: "OK", count: hits.length });
    return reply(text.join("；"), "OK", sources, id);
  }

  function addMsg(role, r) {
    var row = document.createElement("div");
    row.className = "demo-msg " + role;
    var body = document.createElement("div");
    body.className = "demo-msg-text";
    body.textContent = r.answer;
    var meta = document.createElement("div");
    meta.className = "demo-msg-meta";
    meta.textContent = r.code + " · " + r.trace_id + (r.sources.length ? " · " + r.sources.join(", ") : "");
    row.appendChild(body);
    row.appendChild(meta);
    chat.appendChild(row);
    chat.scrollTop = chat.scrollHeight;
  }

  function renderTraces() {
    var box = document.getElementById("demo-traces");
    if (!box) return;
    box.innerHTML = "";
    var rows = state.traces.slice(-12).reverse();
    if (!rows.length) {
      box.innerHTML = '<p class="demo-empty">还没有轨迹，先在「终端用户」里问一句。</p>';
      return;
    }
    for (var i = 0; i < rows.length; i++) {
      var item = document.createElement("div");
      item.className = "demo-trace";
      var bits = [];
      for (var k in rows[i]) {
        if (k !== "step") bits.push(k + "=" + rows[i][k]);
      }
      item.textContent = rows[i].step + " · " + bits.join(" · ");
      box.appendChild(item);
    }
  }

  function renderDocs() {
    var box = document.getElementById("demo-docs");
    if (!box) return;
    box.innerHTML = "";
    for (var i = 0; i < state.docs.length; i++) {
      var d = state.docs[i];
      var row = document.createElement("div");
      row.className = "demo-doc";
      var label = document.createElement("span");
      label.textContent = d.id + "@" + d.version + " · " + (d.online ? "已发布" : "已下线");
      var btn = document.createElement("button");
      btn.type = "button";
      btn.textContent = d.online ? "下线" : "发布";
      btn.setAttribute("data-docid", d.id);
      row.appendChild(label);
      row.appendChild(btn);
      box.appendChild(row);
    }
  }

  function ask(q) {
    addMsg("user", { answer: q, code: "ASK", sources: [], trace_id: "—" });
    addMsg("bot", dispatch(q));
    renderTraces();
    if (!playing) setStep(1, "已产生 trace，切到「客服坐席」看它");
  }

  function findDocBtn(target) {
    while (target && target !== document) {
      if (target.getAttribute && target.getAttribute("data-docid")) return target;
      target = target.parentNode;
    }
    return null;
  }

  document.querySelectorAll("[data-demoask]").forEach(function (b) {
    b.addEventListener("click", function () { ask(b.getAttribute("data-demoask")); });
  });
  compose.addEventListener("submit", function (e) {
    e.preventDefault();
    var input = byId("demo-input");
    if (!input) return;
    var v = input.value;
    input.value = "";
    ask(v);
  });
  document.querySelectorAll("[data-demorole]").forEach(function (tab) {
    tab.addEventListener("click", function () {
      document.querySelectorAll("[data-demorole]").forEach(function (t) { t.classList.remove("active"); });
      document.querySelectorAll("[data-demopane]").forEach(function (p) { p.classList.remove("active"); });
      tab.classList.add("active");
      var pane = document.querySelector('[data-demopane="' + tab.getAttribute("data-demorole") + '"]');
      if (pane) pane.classList.add("active");
    });
  });
  escalate.addEventListener("click", function () {
    var id = tid();
    state.step = "escalated";
    span("escalate", id, { code: "E_ESCALATED" });
    addMsg("bot", reply("坐席已接管当前会话", "E_ESCALATED", [], id));
    if (!playing) setStep(2, "状态已转人工，切到「运营管理员」下线文档试试");
  });
  docs.addEventListener("click", function (e) {
    var btn = findDocBtn(e.target);
    if (!btn) return;
    var id = btn.getAttribute("data-docid");
    for (var i = 0; i < state.docs.length; i++) {
      if (state.docs[i].id === id) state.docs[i].online = !state.docs[i].online;
    }
    renderDocs();
    if (!playing) setStep(3, "文档已变更，切回「终端用户」再问同一句验证效果");
  });

  function resetDemo() {
    for (var i = 0; i < state.docs.length; i++) state.docs[i].online = true;
    state.step = "new";
    state.traces = [];
    chat.innerHTML = "";
    renderDocs();
    renderTraces();
  }

  function autoplay() {
    if (playing) return;
    playing = true;
    resetDemo();
    autoplayBtn.textContent = "演示中…";
    activateRole("user");
    setStep(1, "① 用户问「退款政策」→ 得到带来源的答案与 trace");
    ask("退款政策");
    setTimeout(function () {
      activateRole("agent");
      setStep(2, "② 坐席看到刚产生的 trace，点人工接管");
      escalate.click();
      setTimeout(function () {
        activateRole("admin");
        setStep(3, "③ 管理员下线 policy-v3");
        var docBtn = document.querySelector('[data-docid="policy-v3"]');
        if (docBtn) docBtn.click();
        setTimeout(function () {
          activateRole("user");
          setStep(3, "④ 回用户端再问同一句 → 变成拒答，闭环完成");
          ask("退款政策");
          playing = false;
          autoplayBtn.textContent = "▶ 一键走通闭环";
        }, 700);
      }, 700);
    }, 700);
  }
  autoplayBtn.addEventListener("click", autoplay);

  addMsg("bot", reply("你好，我可以回答政策问题或查订单。试试下面的快捷问题。", "OK", [], "tr-0"));
  renderTraces();
  renderDocs();
})();
