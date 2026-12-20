// The short on a page: a muted loop loads nothing until it comes near the screen, then plays unless the reader
// asked for less motion (with a button to stop it); a YouTube video loads only when it is asked for. Things
// marked data-reveal rise into view once. The journal filters posts by topic.
(function () {
  window.gothicSite = true;  // the page's inline script shows everything if this never runs
  const map = document.querySelector("[data-helios]");
  if (map) {
    map.classList.add("loading");
    import(map.dataset.helios).then(module => module.openMap(map)).catch(error => {
      console.error("Could not load the roadmap", error);
      map.classList.add("unavailable");
      map.classList.remove("loading", "ready");
    });
  }
  var ru = document.documentElement.lang === "ru";
  var still = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  document.querySelectorAll("video.loop").forEach(function (video) {
    var source = video.querySelector("source[data-src]");
    var button = document.createElement("button");
    button.type = "button";
    button.className = "toggle";
    function label() {
      button.textContent = video.paused ? (ru ? "Пустить" : "Play") : (ru ? "Пауза" : "Pause");
    }
    // Keep the native lazy image until the player takes over, including without JavaScript.
    function showPoster() {
      var poster = video.parentNode.querySelector(".loop-still");
      if (!poster) return;
      video.poster = poster.src;
      poster.remove();
    }
    function load() {
      if (source && !source.getAttribute("src")) {
        source.setAttribute("src", source.getAttribute("data-src"));
        video.load();
      }
    }
    function play() {
      showPoster();
      load();
      var p = video.play();
      if (p && p.catch) p.catch(label);
    }
    button.addEventListener("click", function () {
      if (video.paused) play(); else video.pause();
    });
    video.addEventListener("play", label);
    video.addEventListener("pause", label);
    video.parentNode.appendChild(button);
    label();
    function show() {
      if (!still && !source.hasAttribute("src")) play();
      else showPoster();
    }
    if ("IntersectionObserver" in window) {
      // near: less than the section's own top padding below the screen, so the first screen never loads it
      var near = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting) {
          near.disconnect();
          show();
        }
      }, { rootMargin: "0px 0px 64px 0px" });
      near.observe(video.parentNode);
    } else {
      show();
    }
  });

  document.querySelectorAll("button.yt").forEach(function (button) {
    button.addEventListener("click", function () {
      var frame = document.createElement("iframe");
      frame.src = "https://www.youtube-nocookie.com/embed/" + encodeURIComponent(button.dataset.id) +
        "?autoplay=1&playsinline=1&rel=0";
      frame.title = button.getAttribute("aria-label") || "YouTube";
      frame.allow = "autoplay; encrypted-media; picture-in-picture; fullscreen";
      frame.allowFullscreen = true;
      button.replaceWith(frame);
      frame.focus();
    });
  });

  // Neighbours in one row arrive one after another; the steps of the track light up in order.
  document.querySelectorAll(".cards").forEach(function (list) {
    Array.prototype.forEach.call(list.children, function (item, i) {
      item.style.setProperty("--i", i % 4);
    });
  });
  document.querySelectorAll(".flow li").forEach(function (item, i) {
    item.style.setProperty("--i", i);
  });

  var marked = document.querySelectorAll("[data-reveal]");
  if ("IntersectionObserver" in window) {
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-in");
          seen.unobserve(entry.target);
        }
      });
    }, { rootMargin: "0px 0px -10% 0px", threshold: 0.15 });
    marked.forEach(function (el) { seen.observe(el); });
  } else {
    marked.forEach(function (el) { el.classList.add("is-in"); });
  }

  // The diary's paper and the footer's valley (backgrounds, which a browser can not load lazily) are asked
  // for one screen before they come into view.
  var painted = document.querySelectorAll(".diary, .foot");
  if ("IntersectionObserver" in window) {
    var soon = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (entry.isIntersecting) {
          entry.target.classList.add("is-near");
          soon.unobserve(entry.target);
        }
      });
    }, { rootMargin: "100% 0px" });
    painted.forEach(function (el) { soon.observe(el); });
  } else {
    painted.forEach(function (el) { el.classList.add("is-near"); });
  }

  const topics = document.querySelector(".topic-filter");
  if (topics) {
    topics.hidden = false;
    const posts = document.querySelectorAll(".devlog [data-topic]");
    topics.addEventListener("click", event => {
      const current = event.target.closest("button");
      if (!current) return;
      for (const choice of topics.querySelectorAll("button")) {
        choice.setAttribute("aria-pressed", String(current === choice));
      }
      for (const post of posts) {
        post.hidden = !!current.value && post.dataset.topic !== current.value;
      }
    });
  }
})();
