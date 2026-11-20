from bs4 import BeautifulSoup
import re

def extract_toc_from_html(html_content):
    soup = BeautifulSoup(html_content, 'html.parser')
    toc_items = []
    headings = soup.find_all(['h2', 'h3'])
    
    for heading in headings:
        text = heading.get_text(strip=True)
        if not text:
            continue

        if not heading.get('id'):
            slug = re.sub(r'[^\w\s-]', '', text).strip().lower()
            slug = re.sub(r'[-\s]+', '-', slug)
            if not slug:
                slug = f"heading-{len(toc_items)}"
            heading['id'] = slug
        else:
            slug = heading['id']
            
        toc_items.append({
            'text': text,
            'id': slug,
            'level': int(heading.name[1]) 
        })
    
    return str(soup), toc_items