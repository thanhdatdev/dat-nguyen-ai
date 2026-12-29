(() => {
  // A copy button says "Copied" on itself. If the browser blocks it, the text is selected and a message is shown.
  const copyable = (button, box, text, blocked) => {
    const result = box.querySelector('.result');
    const label = button.querySelector('span');
    const idle = label.textContent;
    let timer;
    const say = (words, kind) => {
      result.querySelector('p').textContent = words;
      if (kind) result.dataset.kind = kind; else delete result.dataset.kind;
    };
    const copied = (on) => {
      clearTimeout(timer);
      button.classList.toggle('done', on);
      label.textContent = on ? 'Copied' : idle;
      if (on) timer = setTimeout(() => { copied(false); say(''); }, 2500);
    };
    button.addEventListener('click', async () => {
      button.disabled = true;
      try {
        await navigator.clipboard.writeText(text.textContent.trim());
        say('Prompt copied', 'ok');
        copied(true);
      } catch {
        copied(false);
        blocked?.();
        const range = document.createRange();
        range.selectNodeContents(text);
        getSelection().removeAllRanges();
        getSelection().addRange(range);
        say('Your browser blocked copying. The prompt is selected, so you can copy it yourself.', 'fail');
      }
      button.disabled = false;
      button.focus({ preventScroll: true });
    });
    return say;
  };

  document.querySelectorAll('[data-prompt]').forEach((box) => copyable(box.querySelector('[data-copy]'), box, box.querySelector('.prompt-text')));

  // Find the mistake. Places are [x, y, radius] in percent of the picture; the radius is a share of its width.
  const rounds = [...document.querySelectorAll('.round')];
  rounds.forEach((round, n) => {
    const spots = JSON.parse(round.dataset.spots);
    const scene = round.querySelector('.scene');
    const miss = round.querySelector('.miss');
    let tries = 0;
    const found = () => { round.classList.add('found'); round.querySelector('.answer').focus({ preventScroll: true }); };
    round.classList.toggle('now', n === 0);
    scene.addEventListener('click', (e) => {
      if (round.classList.contains('found')) return;
      const box = scene.getBoundingClientRect();
      const reach = 22; // half a fingertip
      const hit = spots.some(([x, y, r]) => Math.hypot(e.clientX - box.left - box.width * x / 100, e.clientY - box.top - box.height * y / 100) <= Math.max(reach, box.width * r / 100));
      if (hit) return found();
      tries += 1;
      miss.textContent = tries === 1 ? 'That part is fine.' : `That’s fine too. ${tries} tries so far.`;
    });
    round.querySelector('[data-tell]').addEventListener('click', found);
    round.querySelector('[data-next]').addEventListener('click', () => {
      const next = rounds[(n + 1) % rounds.length];
      if (n + 1 === rounds.length) rounds.forEach((r) => { r.classList.remove('found'); r.querySelector('.miss').textContent = ''; });
      round.classList.remove('now');
      next.classList.add('now');
      next.querySelector('[data-tell]').focus({ preventScroll: true });
    });
  });

  // YouTube loads only when someone presses play. Without JavaScript the link opens YouTube.
  document.querySelectorAll('[data-video]').forEach((box) => {
    box.querySelector('a').addEventListener('click', (e) => {
      if (e.metaKey || e.ctrlKey || e.shiftKey) return;
      e.preventDefault();
      const frame = document.createElement('iframe');
      frame.src = `https://www.youtube-nocookie.com/embed/${box.dataset.video}?autoplay=1&rel=0`;
      frame.title = box.dataset.title;
      frame.allow = 'autoplay; encrypted-media; fullscreen; picture-in-picture';
      frame.allowFullscreen = true;
      frame.referrerPolicy = 'strict-origin-when-cross-origin';
      box.replaceChildren(frame);
      frame.focus();
    });
  });
})();
