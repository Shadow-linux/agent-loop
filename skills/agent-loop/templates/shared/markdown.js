'use strict';
// Encode every display string once at the HTML boundary, including quoted attributes.
// Free text is never a selector or URL.
const entities = { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' };
const escaped = (s) => s.replace(/[&<>"']/g, (character) => entities[character]);
const sourceText = (s) =>
  String(s).replace(
    /&(?:amp|lt|gt|quot|#39);/g,
    (token) =>
      ({
        '&amp;': '&',
        '&lt;': '<',
        '&gt;': '>',
        '&quot;': '"',
        '&#39;': "'",
      })[token]
  );

// The bundle uses Marked as a lexer only. Every output tag is chosen here, and every
// text node is encoded. Notes cannot supply markup, attributes, URLs or actions.
function markdownTokens(tokens, depth = 0, levelOffset = 2) {
  if (depth > 24) return tokens.map(t => escaped(t.raw || '')).join('');
  const children = t => markdownTokens(t.tokens || [], depth + 1, levelOffset);
  return tokens.map(t => {
    switch (t.type) {
      case 'space': case 'html': return '';
      case 'br': return '<br>';
      case 'hr': return '<hr>';
      case 'paragraph': return '<p>' + children(t) + '</p>';
      case 'heading': {
        const level = Math.min(6, Math.max(3, t.depth + levelOffset));
        return '<h' + level + '>' + children(t) + '</h' + level + '>';
      }
      case 'strong': case 'em': case 'del': case 'blockquote':
        return '<' + t.type + '>' + children(t) + '</' + t.type + '>';
      case 'codespan': return '<code>' + escaped(t.text) + '</code>';
      case 'code': return '<pre><code>' + escaped(t.text) + '</code></pre>';
      case 'link': case 'image': case 'text':
        return t.tokens ? children(t) : escaped(t.text || '');
      case 'list': {
        const tag = t.ordered ? 'ol' : 'ul';
        const start = t.ordered && Number.isInteger(t.start) ? ' start="' + t.start + '"' : '';
        return '<' + tag + start + '>' + t.items.map(item =>
          '<li' + (item.task ? ' class="checkItem"' : '') + '>' + children(item) + '</li>'
        ).join('') + '</' + tag + '>';
      }
      case 'checkbox': {
        const english = document.documentElement.lang === 'en';
        const label = t.checked ? (english ? 'Checked' : '已勾选') : (english ? 'Unchecked' : '未勾选');
        return '<span class="readCheck' + (t.checked ? ' checked' : '') + '"><span class="sr">' +
          label + '</span>' + (t.checked ? icon('done') : '') + '</span>';
      }
      case 'table': {
        const row = (cells, head) => '<tr>' + cells.map((cell, i) => {
          const tag = head ? 'th' : 'td';
          const align = t.align[i] === 'right' ? 'right' : t.align[i] === 'center' ? 'center' : 'left';
          return '<' + tag + (head ? ' scope="col"' : '') + ' style="text-align:' + align + '">' +
            children(cell) + '</' + tag + '>';
        }).join('') + '</tr>';
        return '<div class="readTable" tabindex="0" role="region" aria-label="文档表格"><table><thead>' +
          row(t.header, true) + '</thead><tbody>' + t.rows.map(cells => row(cells, false)).join('') +
          '</tbody></table></div>';
      }
      default: return escaped(t.text || t.raw || '');
    }
  }).join('');
}

// Project strings arrive HTML-encoded. Decode once for the lexer, then escape text
// at the rendering boundary. Small summaries stay inline even inside a button.
function mdInline(value) {
  if (!value || !/[*_~`\[\\]/.test(value)) return value || '';
  try { return markdownTokens(marked.Lexer.lexInline(sourceText(value))); }
  catch { return value; }
}
function mdBlock(value, firstLevel = 4) {
  if (!value) return '';
  let html;
  try {
    const tokens = marked.lexer(sourceText(value), { gfm: true, breaks: true });
    const level = tokens.reduce((n, t) => t.type === 'heading' ? Math.min(n, t.depth) : n, 6);
    html = markdownTokens(tokens, 0, firstLevel - level);
  }
  catch { html = '<p>' + value + '</p>'; }
  return html ? '<div class="markdown">' + html + '</div>' : '';
}
