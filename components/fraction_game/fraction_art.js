export function fractionArt(num, den, options = {}) {
  const { filled = num, size = 168, label = "" } = options;
  const cx = size / 2;
  const radius = size * 0.41;
  const slices = Math.max(2, Math.min(10, den || 2));
  const colored = Math.max(0, Math.min(slices, filled || 0));
  const paths = Array.from({ length: slices }, (_, index) => {
    const start = (index / slices) * Math.PI * 2 - Math.PI / 2;
    const end = ((index + 1) / slices) * Math.PI * 2 - Math.PI / 2;
    const x1 = cx + radius * Math.cos(start);
    const y1 = cx + radius * Math.sin(start);
    const x2 = cx + radius * Math.cos(end);
    const y2 = cx + radius * Math.sin(end);
    const largeArc = end - start > Math.PI ? 1 : 0;
    const fill = index < colored ? `url(#hatch-${size})` : "#fffdf8";
    return `<path d="M ${cx} ${cx} L ${x1} ${y1} A ${radius} ${radius} 0 ${largeArc} 1 ${x2} ${y2} Z" fill="${fill}" stroke="#75543e" stroke-width="2.5"/>`;
  }).join("");
  return `<svg class="fraction-art" viewBox="0 0 ${size} ${size}" role="img" aria-label="${label || `${colored}조각 색칠`}">
    <defs><pattern id="hatch-${size}" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="9" height="9" fill="#ffd66b"/><path d="M 0 0 L 0 9" stroke="#d88924" stroke-width="3"/></pattern></defs>
    ${paths}<circle cx="${cx}" cy="${cx}" r="${radius}" fill="none" stroke="#75543e" stroke-width="3"/>
  </svg>`;
}

export function barArt(num, den, label = "") {
  const safeDen = Math.max(2, Math.min(10, den || 2));
  const safeNum = Math.max(0, Math.min(safeDen, num || 0));
  const cells = Array.from({ length: safeDen }, (_, index) =>
    `<rect x="${index * 100 / safeDen}" y="2" width="${100 / safeDen}" height="34" fill="${index < safeNum ? "url(#bar-hatch)" : "#fffdf8"}" stroke="#75543e" stroke-width="2"/>`
  ).join("");
  return `<svg class="bar-art" viewBox="0 0 100 38" role="img" aria-label="${label || `${safeNum}/${safeDen}`}">
    <defs><pattern id="bar-hatch" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(35)"><rect width="7" height="7" fill="#ffd66b"/><path d="M 0 0 L 0 7" stroke="#d88924" stroke-width="2"/></pattern></defs>${cells}
  </svg>`;
}
