class Extractor:
    def extract(self, soup, url):
        """
        Extracts title, metadata, and main content body from a BeautifulSoup object.
        """
        if not soup:
            return None
            
        title = soup.title.string if soup.title else ""
        
        # Try to find a meta description
        meta_desc = soup.find("meta", attrs={"name": "description"})
        description = meta_desc["content"] if meta_desc and "content" in meta_desc.attrs else ""
        
        # Try to find main content
        article = soup.find("article")
        if article:
            body = article.get_text(separator=" ")
        else:
            # Fallback to body
            body_tag = soup.find("body")
            body = body_tag.get_text(separator=" ") if body_tag else ""
            
        return {
            "url": url,
            "title": title,
            "description": description,
            "body": body
        }
