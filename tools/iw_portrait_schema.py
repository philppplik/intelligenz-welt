"""Structured data mirrors the visible editorial portrait and breadcrumb trail."""

def portrait_schema(base, path, index, label, title, summary, group, row,
                    published, checked, citations, company=None, faq=None):
    canonical = base+path
    entity_id = canonical + ('#organization' if group == 'companies' else '#model' if group == 'models' else '#benchmark')
    subject = {'@type':'Organization' if group=='companies' else 'Thing',
               '@id':entity_id,'name':title,'description':summary}
    article = {'@type':'Article','@id':canonical+'#portrait','headline':title+' im Portrait',
               'description':summary,'inLanguage':'de',
               'url':canonical,'mainEntityOfPage':{'@type':'WebPage','@id':canonical},
               'author':{'@type':'Person','name':'Philipp Paulik'},
               'publisher':{'@type':'Organization','name':'Intelligenz Welt','url':base+'/'},
               'about':{'@id':entity_id},'citation':citations,
               'datePublished':published,'dateModified':checked,
               'isPartOf':{'@type':'CollectionPage','@id':base+index+'#collection'}}
    if company:
        company_id, company_name = company
        article['mentions']={'@type':'Organization','@id':base+company_id+'#organization','name':company_name}
    breadcrumb={'@type':'BreadcrumbList','@id':canonical+'#breadcrumb',
                'itemListElement':[{'@type':'ListItem','position':i,'name':name,'item':base+url}
                                   for i,(name,url) in enumerate([('Intelligenz Welt','/'),(label,index),(title,path)],1)]}
    graph = [article, subject, breadcrumb]
    # The visible question block is mirrored here so answer engines can quote it.
    if faq:
        graph.append({'@type':'FAQPage','@id':canonical+'#faq',
                      'mainEntity':[{'@type':'Question','name':q,
                                     'acceptedAnswer':{'@type':'Answer','text':a}} for q, a in faq]})
    return {'@context':'https://schema.org','@graph':graph}
