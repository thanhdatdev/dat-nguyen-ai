(() => {
  document.querySelectorAll('[data-art]').forEach((el) => {
    const words = el.querySelector('.words');
    const picture = el.querySelector('.picture');
    const result = el.querySelector('.result');
    const button = el.querySelector('[data-copy]');
    const say = (text, kind) => {
      result.querySelector('p').textContent = text;
      if (kind) result.dataset.kind = kind; else delete result.dataset.kind;
    };
    const show = (what) => {
      el.dataset.show = what;
      words.inert = what !== 'words';
      words.tabIndex = what === 'words' ? 0 : -1;
      picture.setAttribute('aria-hidden', String(what === 'words'));
    };
    const failed = () => {
      el.querySelector('input[value="words"]').checked = true;
      show('words');
      say('The picture didn’t load. You can still read the prompt, or reload the page to try again.', 'fail');
    };

    show(el.querySelector('input:checked').value);
    el.querySelectorAll('input').forEach((r) => r.addEventListener('change', () => { show(r.value); say(''); }));
    if (picture.complete && picture.currentSrc && !picture.naturalWidth) failed();
    picture.addEventListener('error', failed);
    picture.addEventListener('load', () => el.classList.add('loaded'));
    if (picture.complete && picture.naturalWidth) el.classList.add('loaded');

    button.addEventListener('click', async () => {
      button.disabled = true;
      try {
        await navigator.clipboard.writeText(words.textContent.trim());
        say('Copied. Paste it into any AI drawing tool. Your picture will look a little different from mine.', 'ok');
      } catch {
        el.querySelector('input[value="words"]').checked = true;
        show('words');
        const range = document.createRange();
        range.selectNodeContents(words.querySelector('p'));
        getSelection().removeAllRanges();
        getSelection().addRange(range);
        say('Your browser blocked copying. The prompt is selected, so you can copy it yourself.', 'fail');
      }
      button.disabled = false;
      button.focus({ preventScroll: true });
    });
  });

  const links = [...document.querySelectorAll('.links a')];
  const watch = new IntersectionObserver((entries) => entries.forEach(({ target, isIntersecting }) => {
    const link = links.find((l) => l.hash === `#${target.id}`);
    if (isIntersecting) link.setAttribute('aria-current', 'location'); else link.removeAttribute('aria-current');
  }), { rootMargin: '-45% 0px -50% 0px' });
  links.forEach((l) => watch.observe(document.querySelector(l.hash)));
})();
