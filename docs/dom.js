/** Build an element: h('p.note', { onclick }, 'text', child). Text is never parsed as HTML. */
export function h(tag, attributes = {}, ...children) {
  const [name, ...classes] = tag.split('.');
  const element = document.createElement(name);
  element.classList.add(...classes);
  for (const [key, value] of Object.entries(attributes)) {
    if (key.startsWith('on')) element.addEventListener(key.slice(2), value);
    else element.setAttribute(key, value);
  }
  element.append(...children);
  return element;
}

export const link = ({ title, url }, main = false) =>
  h(main ? 'a.key.main' : 'a.key', { href: url, ...(url.startsWith('http') && { target: '_blank', rel: 'noopener' }) }, title);
