"""Strict, script-free editorial media blocks for IW articles."""
from html import escape

POSITIONS = ('center', 'left', 'right')
CSS = '''
.ed .body{display:flow-root}.ed .body>figure.fig{margin:22px auto;clear:both}
.ed .body>figure.fig figcaption{line-height:1.45;margin-top:8px}
.ed .body>:is(h2,h3,.tw,.callout,pre,ul,ol,blockquote){clear:both}
@media(min-width:720px){
.ed .body>figure.fig-left,.ed .body>figure.fig-right{width:42%;margin-block:5px 12px}
.ed .body>figure.fig-left{float:left;margin-right:20px}
.ed .body>figure.fig-right{float:right;margin-left:20px}
}
.ed .body>figure.iw-chart{clear:both;margin:24px 0;padding:clamp(13px,3.5vw,24px);border:1px solid var(--line);border-radius:14px;background:var(--soft);overflow-wrap:anywhere}
.ed .iw-chart figcaption{margin:0 0 14px}.ed .iw-chart figcaption strong{display:block;color:var(--fg);font-size:1.16rem;line-height:1.25;margin-bottom:5px}
.ed .iw-chart table{width:100%;border-collapse:collapse;font-size:.89rem;table-layout:fixed}.ed .iw-chart :is(th,td){padding:8px 0;text-align:left;border-bottom:1px solid var(--line);line-height:1.3}
.ed .iw-chart :is(th,td):last-child{text-align:right;width:32%;white-space:nowrap;font-variant-numeric:tabular-nums}
.ed .iw-chart tbody th{padding-right:12px;text-transform:none;letter-spacing:normal;color:var(--fg)}.ed .iw-chart-track{background:var(--line);display:block;height:7px;margin-top:5px;border-radius:10px;overflow:hidden}.ed .iw-chart-bar{display:block;background:var(--ac);width:var(--size);height:100%}
.ed .iw-chart-note{font-size:.8rem;color:var(--mut);margin:10px 0 0}
'''


def chart_error(block, n_sources):
    if not all(isinstance(block.get(k), str) and 0 < len(block[k].strip()) <= maxlen for k,maxlen in (('title',140),('caption',360),('unit',32),('category',36))):
        return 'chart needs a short title, caption, category and unit'
    limit, source, rows = block.get('maximum'), block.get('source'), block.get('rows')
    if type(limit) is not int or not 1 <= limit <= 999999:
        return 'chart maximum must be a positive integer up to 999999'
    if type(source) is not int or not 1 <= source <= n_sources:
        return 'chart needs a valid source index'
    if not isinstance(rows,list) or not 2 <= len(rows) <= 12:
        return 'chart needs 2 to 12 rows'
    seen=set()
    for row in rows:
        if not isinstance(row,list) or len(row) != 2:
            return 'chart row must contain a label and an integer'
        label,value=row
        if not isinstance(label,str) or not 0 < len(label.strip()) <= 140 or label.strip() in seen or type(value) is not int or not 0 <= value <= limit:
            return 'chart row has an invalid or duplicate label, or a value outside the scale'
        seen.add(label.strip())
    return None


def chart_html(block, inline, n_sources):
    problem=chart_error(block,n_sources)
    if problem: raise ValueError(problem)
    maximum=block['maximum']
    rows=''.join(f'<tr><th scope="row">{escape(label)}<span aria-hidden="true" class="iw-chart-track">'
                 f'<span class="iw-chart-bar" style="--size:{100*value/maximum:.3f}%"></span></span></th>'
                 '<td>'+format(value,',').replace(',','.')+'</td></tr>' for label,value in block['rows'])
    header=escape(block['unit']); category=escape(block['category']); axis=format(maximum,',').replace(',','.')
    reference=inline('Quelle [%s]' % block['source'])
    return (f'<figure class="iw-chart"><figcaption><strong>{escape(block["title"])}</strong>'
            f'{escape(block["caption"])}</figcaption><table aria-label="{escape(block["title"], quote=True)}"><thead><tr>'
            f'<th scope="col">{category}</th><th scope="col">{header}</th></tr></thead><tbody>{rows}</tbody></table>'
            f'<p class="iw-chart-note">Skala: 0 bis {axis}. {reference}</p></figure>')
