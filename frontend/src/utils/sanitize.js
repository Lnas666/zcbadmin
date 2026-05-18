const TAGS_WHITELIST = [
  'p', 'br', 'span', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
  'strong', 'b', 'em', 'i', 'u', 's', 'sub', 'sup',
  'ul', 'ol', 'li', 'dl', 'dt', 'dd',
  'table', 'thead', 'tbody', 'tfoot', 'tr', 'th', 'td', 'caption',
  'blockquote', 'pre', 'code', 'hr',
  'a', 'img'
]

const ATTRS_WHITELIST = {
  '*': ['class', 'style', 'id'],
  'a': ['href', 'title', 'target'],
  'img': ['src', 'alt', 'width', 'height']
}

const STYLE_WHITELIST = [
  'color', 'background-color', 'font-size', 'font-weight', 'font-style',
  'text-align', 'text-decoration', 'line-height', 'margin', 'padding',
  'border', 'width', 'height'
]

function escapeHtml(str) {
  if (typeof str !== 'string') return ''
  return str
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#039;')
}

function sanitizeStyle(style) {
  if (!style) return ''
  const styles = style.split(';').filter(Boolean)
  return styles
    .filter(s => {
      const prop = s.split(':')[0]?.trim().toLowerCase()
      return STYLE_WHITELIST.includes(prop)
    })
    .join(';')
}

function sanitizeAttr(tag, attrName, attrValue) {
  if (attrName === 'style') {
    return sanitizeStyle(attrValue)
  }
  if (attrName === 'href') {
    if (attrValue.startsWith('javascript:') || attrValue.startsWith('data:')) {
      return ''
    }
    return attrValue
  }
  if (attrName === 'src') {
    if (attrValue.startsWith('javascript:')) {
      return ''
    }
    return attrValue
  }
  return attrValue
}

export function sanitizeHtml(html) {
  if (!html || typeof html !== 'string') return ''
  
  let result = ''
  let pos = 0
  
  while (pos < html.length) {
    const tagStart = html.indexOf('<', pos)
    
    if (tagStart === -1) {
      result += escapeHtml(html.slice(pos))
      break
    }
    
    result += escapeHtml(html.slice(pos, tagStart))
    
    const tagEnd = html.indexOf('>', tagStart)
    if (tagEnd === -1) {
      result += escapeHtml(html.slice(tagStart))
      break
    }
    
    const tagContent = html.slice(tagStart + 1, tagEnd)
    
    if (tagContent.startsWith('!--')) {
      const commentEnd = html.indexOf('-->', tagStart)
      if (commentEnd === -1) {
        pos = html.length
      } else {
        pos = commentEnd + 3
      }
      continue
    }
    
    if (tagContent.startsWith('/')) {
      const tagName = tagContent.slice(1).trim().toLowerCase()
      if (TAGS_WHITELIST.includes(tagName)) {
        result += `</${tagName}>`
      }
      pos = tagEnd + 1
      continue
    }
    
    const match = tagContent.match(/^(\w+)/)
    if (!match) {
      pos = tagEnd + 1
      continue
    }
    
    const tagName = match[1].toLowerCase()
    
    if (!TAGS_WHITELIST.includes(tagName)) {
      pos = tagEnd + 1
      continue
    }
    
    const attrString = tagContent.slice(match[1].length)
    const attrs = []
    const attrRegex = /(\w+)=["']([^"']*)["']/g
    let attrMatch
    
    while ((attrMatch = attrRegex.exec(attrString)) !== null) {
      const attrName = attrMatch[1].toLowerCase()
      const allowedAttrs = ATTRS_WHITELIST['*'] || []
      const tagAttrs = ATTRS_WHITELIST[tagName] || []
      
      if (allowedAttrs.includes(attrName) || tagAttrs.includes(attrName)) {
        const sanitizedValue = sanitizeAttr(tagName, attrName, attrMatch[2])
        if (sanitizedValue) {
          attrs.push(`${attrName}="${sanitizedValue}"`)
        }
      }
    }
    
    const isSelfClosing = tagContent.endsWith('/')
    if (attrs.length > 0) {
      result += `<${tagName} ${attrs.join(' ')}${isSelfClosing ? ' /' : ''}>`
    } else {
      result += `<${tagName}${isSelfClosing ? ' /' : ''}>`
    }
    
    pos = tagEnd + 1
  }
  
  return result
}

export default {
  sanitizeHtml
}
