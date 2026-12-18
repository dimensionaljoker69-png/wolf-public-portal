// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
(function () {
  "use strict";

  const INGRESS_URL =
    "https://script.google.com/macros/s/AKfycbzq22Umx3ZfbYHN_tZHP6of1dY5oLG5Av_ZwB8J8qgNZt3ZNuwQ4bbBm74ZTG1zMq3-Gw/exec";
  const QUEUE_KEY = "wolf_feedback_queue_v1";
  const COOLDOWN_KEY = "wolf_feedback_last_ts";
  const LANG_KEY = "wolf_lang_v1";
  const COOLDOWN_MS = 30000;

  const I18N = {
    en: {
      name: "English",
      dir: "ltr",
      back: "← Hub",
      backFull: "← Return to Hub",
      btn: "Feedback",
      btnFull: "Field Notes",
      title: "Visitor Field Notes",
      langTitle: "Language / Region",
      fullPage: "Translate Full Page",
      page: "Page",
      type: "SIGNAL TYPE",
      idea: "Idea / Upgrade",
      bug: "Layout / Mobile Glitch",
      vibe: "First Impression",
      handle: "CALLSIGN (OPTIONAL)",
      handlePh: "Guest / Handle",
      note: "YOUR NOTE (MAX 500 CHARS)",
      notePh: "How did this look on your screen?",
      send: "TRANSMIT NOTE",
      sending: "Transmitting note...",
      sent: "Signal logged. Appreciate the feedback.",
      queued: "Saved offline; will sync when connected.",
      empty: "Enter a note before transmitting.",
      wait: "Wait {s}s before next note.",
    },
    es: {
      name: "Español",
      dir: "ltr",
      back: "← Inicio",
      backFull: "← Volver al Inicio",
      btn: "Opinión",
      btnFull: "Notas / Opinión",
      title: "Notas de Visitantes",
      langTitle: "Idioma / Región",
      fullPage: "Traducir Toda la Página",
      page: "Página",
      type: "TIPO DE SEÑAL",
      idea: "Idea / Mejora",
      bug: "Error Visual / Móvil",
      vibe: "Primera Impresión",
      handle: "ALIAS (OPCIONAL)",
      handlePh: "Invitado / Alias",
      note: "TU NOTA (MÁX. 500 CARACTERES)",
      notePh: "¿Cómo se vio en tu pantalla?",
      send: "ENVIAR NOTA",
      sending: "Transmitiendo nota...",
      sent: "Señal registrada. ¡Gracias por tu opinión!",
      queued: "Guardado sin conexión; se sincronizará al volver.",
      empty: "Escribe una nota antes de enviar.",
      wait: "Espera {s}s antes de enviar otra nota.",
    },
    pt: {
      name: "Português",
      dir: "ltr",
      back: "← Início",
      backFull: "← Voltar ao Início",
      btn: "Opinião",
      btnFull: "Notas de Campo",
      title: "Notas dos Visitantes",
      langTitle: "Idioma / Região",
      fullPage: "Traduzir Página Inteira",
      page: "Página",
      type: "TIPO DE SINAL",
      idea: "Ideia / Melhoria",
      bug: "Erro Visual / Celular",
      vibe: "Primeira Impressão",
      handle: "CODINOME (OPCIONAL)",
      handlePh: "Visitante / Apelido",
      note: "SUA NOTA (MÁX. 500 CARACTERES)",
      notePh: "Como ficou na sua tela?",
      send: "ENVIAR NOTA",
      sending: "Transmitindo nota...",
      sent: "Sinal registrado. Obrigado pelo retorno!",
      queued: "Salvo offline; sincronizará quando conectar.",
      empty: "Digite uma nota antes de enviar.",
      wait: "Aguarde {s}s antes da próxima nota.",
    },
    fr: {
      name: "Français",
      dir: "ltr",
      back: "← Accueil",
      backFull: "← Retour à l'Accueil",
      btn: "Avis",
      btnFull: "Notes / Avis",
      title: "Notes des Visiteurs",
      langTitle: "Langue / Région",
      fullPage: "Traduire Toute la Page",
      page: "Page",
      type: "TYPE DE SIGNAL",
      idea: "Idée / Amélioration",
      bug: "Bug d'Affichage / Mobile",
      vibe: "Première Impression",
      handle: "INDICATIF (OPTIONNEL)",
      handlePh: "Invité / Pseudo",
      note: "VOTRE NOTE (MAX 500 CAR.)",
      notePh: "Comment s'affiche le site sur votre écran ?",
      send: "TRANSMETTRE",
      sending: "Transmission en cours...",
      sent: "Signal enregistré. Merci pour votre retour.",
      queued: "Enregistré hors ligne ; synchronisation auto.",
      empty: "Écrivez une note avant d'envoyer.",
      wait: "Patientez {s}s avant le prochain envoi.",
    },
    de: {
      name: "Deutsch",
      dir: "ltr",
      back: "← Start",
      backFull: "← Zurück zum Hub",
      btn: "Feedback",
      btnFull: "Feldnotizen",
      title: "Besucher-Notizen",
      langTitle: "Sprache / Region",
      fullPage: "Ganze Seite Übersetzen",
      page: "Seite",
      type: "SIGNALTYP",
      idea: "Idee / Upgrade",
      bug: "Darstellungs- / Mobilfehler",
      vibe: "Erster Eindruck",
      handle: "RUFZEICHEN (OPTIONAL)",
      handlePh: "Gast / Name",
      note: "DEINE NOTIZ (MAX. 500 ZEICHEN)",
      notePh: "Wie sah die Seite auf deinem Bildschirm aus?",
      send: "NOTIZ SENDEN",
      sending: "Wird übertragen...",
      sent: "Signal gespeichert. Danke für dein Feedback.",
      queued: "Offline gespeichert; wird später synchronisiert.",
      empty: "Bitte gib zuerst eine Notiz ein.",
      wait: "Bitte {s}s bis zur nächsten Notiz warten.",
    },
    ar: {
      name: "العربية",
      dir: "rtl",
      back: "الرئيسية ←",
      backFull: "العودة للرئيسية ←",
      btn: "ملاحظات",
      btnFull: "ملاحظات الزوار",
      title: "ملاحظات الزوار",
      langTitle: "اللغة / المنطقة",
      fullPage: "ترجمة الصفحة بالكامل",
      page: "الصفحة",
      type: "نوع الرسالة",
      idea: "فكرة / تطوير",
      bug: "مشكلة عرض / جوال",
      vibe: "انطباع أول",
      handle: "الاسم الرمزي (اختياري)",
      handlePh: "زائر / اسم",
      note: "ملاحظتك (500 حرف كحد أقصى)",
      notePh: "كيف بدت الصفحة على شاشتك؟",
      send: "إرسال الملاحظة",
      sending: "جارٍ الإرسال...",
      sent: "تم تسجيل رسالتك. شكراً لمشاركتك.",
      queued: "تم الحفظ محلياً وسيتم الإرسال عند الاتصال.",
      empty: "اكتب ملاحظة قبل الإرسال.",
      wait: "يرجى الانتظار {s} ثانية قبل الإرسال مجدداً.",
    },
    hi: {
      name: "हिन्दी",
      dir: "ltr",
      back: "← होम",
      backFull: "← हब पर लौटें",
      btn: "सुझाव",
      btnFull: "फ़ील्ड नोट्स",
      title: "विज़िटर नोट्स",
      langTitle: "भाषा / क्षेत्र",
      fullPage: "पूरा पेज अनुवाद करें",
      page: "पेज",
      type: "सिग्नल प्रकार",
      idea: "नया विचार / सुधार",
      bug: "मोबाइल / लेआउट समस्या",
      vibe: "पहला अनुभव",
      handle: "नाम / कॉलसाइन (वैकल्पिक)",
      handlePh: "अतिथि / नाम",
      note: "आपका संदेश (अधिकतम 500 अक्षर)",
      notePh: "आपकी स्क्रीन पर यह कैसा दिखा?",
      send: "संदेश भेजें",
      sending: "भेजा जा रहा है...",
      sent: "संदेश दर्ज हो गया। धन्यवाद!",
      queued: "ऑफ़लाइन सहेजा गया; ऑनलाइन होने पर सिंक होगा।",
      empty: "भेजने से पहले संदेश लिखें।",
      wait: "अगले संदेश से पहले {s} सेकंड रुकें।",
    },
    zh: {
      name: "中文",
      dir: "ltr",
      back: "← 主页",
      backFull: "← 返回主页",
      btn: "反馈",
      btnFull: "访客反馈",
      title: "访客现场笔记",
      langTitle: "语言 / 地区",
      fullPage: "翻译整个页面",
      page: "当前页面",
      type: "反馈类型",
      idea: "创意 / 改进建议",
      bug: "手机 / 排版问题",
      vibe: "第一印象",
      handle: "代号（可选）",
      handlePh: "访客 / 昵称",
      note: "您的留言（最多500字）",
      notePh: "在您的屏幕上显示效果如何？",
      send: "发送留言",
      sending: "正在发送...",
      sent: "信号已记录，感谢您的反馈！",
      queued: "已离线保存，联网后自动同步。",
      empty: "请先输入内容再发送。",
      wait: "请等待 {s} 秒后再发送。",
    },
    ja: {
      name: "日本語",
      dir: "ltr",
      back: "← ホーム",
      backFull: "← ハブへ戻る",
      btn: "感想",
      btnFull: "フィールドノート",
      title: "ビジターノート",
      langTitle: "言語 / 地域",
      fullPage: "ページ全体を翻訳",
      page: "ページ",
      type: "信号タイプ",
      idea: "アイデア / 改善案",
      bug: "表示・スマホ不具合",
      vibe: "第一印象",
      handle: "コールサイン（任意）",
      handlePh: "ゲスト / ハンドル名",
      note: "メッセージ（最大500文字）",
      notePh: "画面での見え方はいかがでしたか？",
      send: "送信する",
      sending: "送信中...",
      sent: "記録しました。フィードバックありがとうございます！",
      queued: "オフライン保存しました。接続時に同期します。",
      empty: "送信前にメッセージを入力してください。",
      wait: "次の送信まで {s} 秒お待ちください。",
    },
    ko: {
      name: "한국어",
      dir: "ltr",
      back: "← 홈",
      backFull: "← 허브로 돌아가기",
      btn: "피드백",
      btnFull: "방문자 노트",
      title: "방문자 필드 노트",
      langTitle: "언어 / 지역",
      fullPage: "전체 페이지 번역",
      page: "페이지",
      type: "신호 유형",
      idea: "아이디어 / 업그레이드",
      bug: "화면 / 모바일 오류",
      vibe: "첫인상",
      handle: "콜사인 (선택)",
      handlePh: "게스트 / 닉네임",
      note: "메모 (최대 500자)",
      notePh: "화면에서 어떻게 보였나요?",
      send: "메모 전송",
      sending: "전송 중...",
      sent: "기록되었습니다. 소중한 의견 감사합니다!",
      queued: "오프라인 저장됨; 연결 시 자동 동기화됩니다.",
      empty: "전송하기 전에 내용을 입력하세요.",
      wait: "다음 메모까지 {s}초 기다려 주세요.",
    },
    ru: {
      name: "Русский",
      dir: "ltr",
      back: "← Главная",
      backFull: "← На Главную",
      btn: "Отзыв",
      btnFull: "Заметки",
      title: "Заметки Посетителей",
      langTitle: "Язык / Регион",
      fullPage: "Перевести Всю Страницу",
      page: "Страница",
      type: "ТИП СИГНАЛА",
      idea: "Идея / Улучшение",
      bug: "Ошибка Вёрстки / Телефона",
      vibe: "Первое Впечатление",
      handle: "ПОЗЫВНОЙ (НЕОБЯЗ.)",
      handlePh: "Гость / Ник",
      note: "ВАША ЗАМЕТКА (ДО 500 СИМВ.)",
      notePh: "Как сайт отображается на вашем экране?",
      send: "ОТПРАВИТЬ",
      sending: "Передача сигнала...",
      sent: "Сигнал записан. Спасибо за отзыв!",
      queued: "Сохранено офлайн; отправится при подключении.",
      empty: "Введите текст перед отправкой.",
      wait: "Подождите {s}с перед следующей отправкой.",
    },
    tl: {
      name: "Tagalog",
      dir: "ltr",
      back: "← Hub",
      backFull: "← Balik sa Hub",
      btn: "Puna",
      btnFull: "Tala ng Bisita",
      title: "Tala ng Bisita",
      langTitle: "Wika / Rehiyon",
      fullPage: "Isalin ang Buong Pahina",
      page: "Pahina",
      type: "URI NG SENYALES",
      idea: "Ideya / Dagdag na Tampok",
      bug: "Sira sa Screen / Mobile",
      vibe: "Unang Impresyon",
      handle: "CALLSIGN (OPSYONAL)",
      handlePh: "Bisita / Pangalan",
      note: "IYONG TALA (MAX 500 CHARS)",
      notePh: "Kumusta ang hitsura sa screen mo?",
      send: "IPADALA ANG TALA",
      sending: "Ipinapadala...",
      sent: "Naitala na. Salamat sa feedback!",
      queued: "Naka-save offline; magsi-sync kapag online na.",
      empty: "Maglagay ng mensahe bago ipadala.",
      wait: "Maghintay ng {s}s bago magpadala ulit.",
    },
  };

  function detectLang() {
    const saved = localStorage.getItem(LANG_KEY);
    if (saved && I18N[saved]) return saved;
    const candidates = navigator.languages && navigator.languages.length
      ? navigator.languages
      : [navigator.language || "en"];
    for (const raw of candidates) {
      const base = String(raw || "").toLowerCase().split("-")[0];
      if (I18N[base]) return base;
    }
    return "en";
  }

  let currentLang = detectLang();

  function t(key) {
    return (I18N[currentLang] && I18N[currentLang][key]) || I18N.en[key] || key;
  }

  function normalizedPath() {
    return window.location.pathname.replace(/\/+$/, "") || "/";
  }

  function isSubPage() {
    const p = normalizedPath();
    return p !== "/" && p !== "/index.html";
  }

  function isInteractiveApp() {
    return normalizedPath().startsWith("/apps/");
  }

  function applyDocumentLang(langCode) {
    currentLang = I18N[langCode] ? langCode : "en";
    localStorage.setItem(LANG_KEY, currentLang);
    document.documentElement.lang = currentLang;
    document.documentElement.dir = I18N[currentLang].dir || "ltr";
  }

  function triggerFullPageTranslate() {
    if (document.getElementById("wf-gt-script")) return;
    window.googleTranslateElementInit = function () {
      if (window.google && window.google.translate) {
        new window.google.translate.TranslateElement(
          { pageLanguage: "en", autoDisplay: false },
          "wf-google-translate"
        );
      }
    };
    const s = document.createElement("script");
    s.id = "wf-gt-script";
    s.src = "https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit";
    s.async = true;
    document.body.appendChild(s);
  }

  function buildUI() {
    if (document.getElementById("wf-dock")) return;
    applyDocumentLang(currentLang);

    const appMode = isInteractiveApp();
    const dock = document.createElement("div");
    dock.id = "wf-dock";
    dock.className = "wf-dock notranslate" + (appMode ? " wf-dock--top" : "");
    dock.setAttribute("translate", "no");

    let backBtn = null;
    if (isSubPage()) {
      backBtn = document.createElement("a");
      backBtn.href = "/";
      backBtn.className = "wf-pill wf-pill--return";
      dock.appendChild(backBtn);
    }

    const langBtn = document.createElement("button");
    langBtn.type = "button";
    langBtn.className = "wf-pill wf-pill--lang";
    langBtn.setAttribute("aria-label", "Language");
    dock.appendChild(langBtn);

    const toggleBtn = document.createElement("button");
    toggleBtn.type = "button";
    toggleBtn.className = "wf-pill wf-pill--feedback";
    dock.appendChild(toggleBtn);

    const backdrop = document.createElement("div");
    backdrop.id = "wf-backdrop";
    backdrop.className = "wf-backdrop";

    const langMenu = document.createElement("aside");
    langMenu.id = "wf-lang-menu";
    langMenu.className = "wf-lang-menu notranslate" + (appMode ? " wf-panel--top" : "");
    langMenu.setAttribute("translate", "no");

    const panel = document.createElement("aside");
    panel.id = "wf-panel";
    panel.className = "wf-panel notranslate" + (appMode ? " wf-panel--top" : "");
    panel.setAttribute("translate", "no");
    panel.setAttribute("aria-label", "Visitor Feedback");

    const pagePath = normalizedPath();

    function renderTexts() {
      const compact = window.innerWidth <= 540;
      if (backBtn) {
        backBtn.textContent = compact ? t("back") : t("backFull");
      }
      langBtn.textContent = `🌐 ${currentLang.toUpperCase()}`;
      toggleBtn.textContent = compact ? t("btn") : t("btnFull");

      const langButtons = Object.keys(I18N)
        .map((code) => {
          const active = code === currentLang ? " is-active" : "";
          return `<button type="button" class="wf-lang-opt${active}" data-lang="${code}">${escapeHtml(I18N[code].name)}</button>`;
        })
        .join("");

      langMenu.innerHTML = [
        '<div class="wf-head">',
        `  <span class="wf-title">${escapeHtml(t("langTitle"))}</span>`,
        '  <button type="button" class="wf-close" data-close="1" aria-label="Close">X</button>',
        "</div>",
        `<div class="wf-lang-grid">${langButtons}</div>`,
        `<button type="button" class="wf-translate-btn" id="wf-full-translate">${escapeHtml(t("fullPage"))}</button>`,
        '<div id="wf-google-translate"></div>',
      ].join("\n");

      const prevCat = panel.querySelector("#wf-category") ? panel.querySelector("#wf-category").value : "IDEA";
      const prevHandle = panel.querySelector("#wf-handle") ? panel.querySelector("#wf-handle").value : "";
      const prevNote = panel.querySelector("#wf-note") ? panel.querySelector("#wf-note").value : "";

      panel.innerHTML = [
        '<div class="wf-head">',
        `  <span class="wf-title">${escapeHtml(t("title"))}</span>`,
        '  <button type="button" class="wf-close" data-close="1" aria-label="Close">X</button>',
        "</div>",
        `<div class="wf-route">${escapeHtml(t("page"))}: ${escapeHtml(pagePath)}</div>`,
        '<form id="wf-form" autocomplete="off">',
        '  <input type="text" name="website_url" class="wf-hp" tabindex="-1" aria-hidden="true">',
        `  <label class="wf-label" for="wf-category">${escapeHtml(t("type"))}</label>`,
        '  <select id="wf-category" name="category" class="wf-select">',
        `    <option value="IDEA">${escapeHtml(t("idea"))}</option>`,
        `    <option value="BUG">${escapeHtml(t("bug"))}</option>`,
        `    <option value="VIBE">${escapeHtml(t("vibe"))}</option>`,
        "  </select>",
        `  <label class="wf-label" for="wf-handle">${escapeHtml(t("handle"))}</label>`,
        `  <input id="wf-handle" name="handle" class="wf-input" maxlength="48" placeholder="${escapeHtml(t("handlePh"))}">`,
        `  <label class="wf-label" for="wf-note">${escapeHtml(t("note"))}</label>`,
        `  <textarea id="wf-note" name="note" class="wf-textarea" maxlength="500" required placeholder="${escapeHtml(t("notePh"))}"></textarea>`,
        `  <button type="submit" id="wf-submit-btn" class="wf-submit">${escapeHtml(t("send"))}</button>`,
        '  <div id="wf-status" class="wf-status" role="status"></div>',
        "</form>",
      ].join("\n");

      panel.querySelector("#wf-category").value = prevCat;
      panel.querySelector("#wf-handle").value = prevHandle;
      panel.querySelector("#wf-note").value = prevNote;
      bindInnerEvents();
    }

    function closeAll() {
      panel.classList.remove("is-open");
      langMenu.classList.remove("is-open");
      backdrop.classList.remove("is-open");
    }

    function openPanel(target) {
      const willOpen = !target.classList.contains("is-open");
      closeAll();
      if (willOpen) {
        target.classList.add("is-open");
        backdrop.classList.add("is-open");
        if (target === panel) {
          const noteEl = document.getElementById("wf-note");
          if (noteEl) noteEl.focus();
        }
      }
    }

    function bindInnerEvents() {
      langMenu.querySelectorAll("[data-close]").forEach((btn) => {
        btn.addEventListener("click", closeAll);
      });
      panel.querySelectorAll("[data-close]").forEach((btn) => {
        btn.addEventListener("click", closeAll);
      });
      langMenu.querySelectorAll(".wf-lang-opt").forEach((btn) => {
        btn.addEventListener("click", function () {
          applyDocumentLang(btn.getAttribute("data-lang"));
          renderTexts();
          openPanel(langMenu);
        });
      });
      const fullTransBtn = document.getElementById("wf-full-translate");
      if (fullTransBtn) {
        fullTransBtn.addEventListener("click", triggerFullPageTranslate);
      }

      const form = document.getElementById("wf-form");
      const statusEl = document.getElementById("wf-status");
      const submitBtn = document.getElementById("wf-submit-btn");

      form.addEventListener("submit", async function (e) {
        e.preventDefault();
        if (form.elements.website_url.value.trim()) {
          form.reset();
          closeAll();
          return;
        }

        const now = Date.now();
        const last = Number(localStorage.getItem(COOLDOWN_KEY) || "0");
        if (now - last < COOLDOWN_MS) {
          const waitSec = Math.ceil((COOLDOWN_MS - (now - last)) / 1000);
          setStatus(statusEl, t("wait").replace("{s}", String(waitSec)), "is-err");
          return;
        }

        const note = form.elements.note.value.trim();
        if (!note) {
          setStatus(statusEl, t("empty"), "is-err");
          return;
        }

        let tz = "UTC";
        try {
          tz = Intl.DateTimeFormat().resolvedOptions().timeZone || "UTC";
        } catch (_err) {}

        const payload = {
          action: "visitor_feedback",
          app_id: "VISITOR_FEEDBACK",
          timestamp_utc: new Date().toISOString(),
          page: pagePath,
          category: form.elements.category.value,
          handle: form.elements.handle.value.trim() || "Anonymous",
          note: note.slice(0, 500),
          lang: currentLang,
          tz: tz,
          viewport: `${window.innerWidth}x${window.innerHeight}`,
        };

        submitBtn.disabled = true;
        setStatus(statusEl, t("sending"), "");

        const sent = await transmitPayload(payload);
        localStorage.setItem(COOLDOWN_KEY, String(Date.now()));

        if (sent) {
          setStatus(statusEl, t("sent"), "is-ok");
          form.reset();
        } else {
          enqueueLocal(payload);
          setStatus(statusEl, t("queued"), "is-ok");
          form.reset();
        }
        submitBtn.disabled = false;
      });
    }

    document.body.appendChild(backdrop);
    document.body.appendChild(langMenu);
    document.body.appendChild(panel);
    document.body.appendChild(dock);

    renderTexts();
    window.addEventListener("resize", () => {
    const ae = document.activeElement;
    if (ae && panel.contains(ae) && ["INPUT", "TEXTAREA", "SELECT"].includes(ae.tagName)) return;
    renderTexts();
  }, { passive: true });
    langBtn.addEventListener("click", () => openPanel(langMenu));
    toggleBtn.addEventListener("click", () => openPanel(panel));
    backdrop.addEventListener("click", closeAll);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeAll();
    });

    flushQueue();
  }

  async function transmitPayload(payload) {
    try {
      await fetch(INGRESS_URL, {
        method: "POST",
        mode: "no-cors",
        headers: { "Content-Type": "text/plain;charset=utf-8" },
        body: JSON.stringify(payload),
      });
      return true;
    } catch (_err) {
      return false;
    }
  }

  function enqueueLocal(payload) {
    try {
      const q = JSON.parse(localStorage.getItem(QUEUE_KEY) || "[]");
      q.push(payload);
      localStorage.setItem(QUEUE_KEY, JSON.stringify(q.slice(-20)));
    } catch (_err) {}
  }

  async function flushQueue() {
    try {
      const q = JSON.parse(localStorage.getItem(QUEUE_KEY) || "[]");
      if (!q.length) return;
      const remaining = [];
      for (const item of q) {
        const ok = await transmitPayload(item);
        if (!ok) remaining.push(item);
      }
      localStorage.setItem(QUEUE_KEY, JSON.stringify(remaining));
    } catch (_err) {}
  }

  function setStatus(el, msg, cls) {
    el.textContent = msg;
    el.className = "wf-status" + (cls ? " " + cls : "");
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", buildUI);
  } else {
    buildUI();
  }
})();
// 🌀🧬🙃☯️🫠🧬🌀#I8A🍎
