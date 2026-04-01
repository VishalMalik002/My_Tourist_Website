import os
import shutil
import re
import glob

def setup_structure():
    root = "d:/Tourist"
    # Create directories
    assets_dir = os.path.join(root, "assets")
    images_dir = os.path.join(assets_dir, "images")
    css_dir = os.path.join(assets_dir, "css")
    js_dir = os.path.join(assets_dir, "js")
    pages_dir = os.path.join(root, "pages")
    
    for d in [assets_dir, images_dir, css_dir, js_dir, pages_dir]:
        os.makedirs(d, exist_ok=True)
        
    return images_dir, pages_dir

def get_files():
    root = "d:/Tourist"
    all_files = [f for f in os.listdir(root) if os.path.isfile(os.path.join(root, f))]
    
    images = []
    htmls = []
    for f in all_files:
        ext = os.path.splitext(f)[1].lower()
        if ext in ['.jpg', '.jpeg', '.png', '.gif', '.jfif', '.avif', '.webp', '.ico']:
            images.append(f)
        elif ext == '.html':
            htmls.append(f)
            
    return images, htmls

def process_html_file(file_path, images, html_files, is_index):
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
        
    # Replace image paths
    for img in images:
        # replace src="img"
        # and url('img') or url("img")
        
        # When in index.html, path to images is assets/images/img
        # When in pages, path to images is ../assets/images/img
        prefix = "assets/images/" if is_index else "../assets/images/"
        
        # Replace src patterns
        content = re.sub(r'src=["\']' + re.escape(img) + r'["\']', f'src="{prefix}{img}"', content, flags=re.IGNORECASE)
        # Replace background patterns
        content = re.sub(r'url\([\'"]?' + re.escape(img) + r'[\'"]?\)', f"url('{prefix}{img}')", content, flags=re.IGNORECASE)
        # Replace href to images (e.g. icon)
        content = re.sub(r'href=["\']' + re.escape(img) + r'["\']', f'href="{prefix}{img}"', content, flags=re.IGNORECASE)

    # Replace HTML paths
    for html in html_files:
        # Avoid replacing self references if they exist, but generally it's fine
        if is_index:
            if html.lower() in ['index.html', 'home.html']: # typically index references home as itself? wait, is home the same as index? Let's just point to index.html
                # For now just use index.html
                if html.lower() == 'index.html': continue
                target = f"pages/{html}"
            else:
                target = f"pages/{html}"
        else:
            if html.lower() in ['index.html', 'home.html']: # index or home
                target = f"../{html}" if html.lower() == 'index.html' else f"../{html}" # wait, keeping home in pages or index? let's keep home in pages. Only index is at root.
            else:
                target = f"{html}" # same directory (pages)
                
        # Actually let's refine this.
        # Everything goes to pages/ EXCEPT index.html.
        
    return content

def main():
    images_dir, pages_dir = setup_structure()
    images, htmls = get_files()
    root = "d:/Tourist"
    
    # Let's decide which files stay in root:
    # index.html stays in root. The rest go to pages.
    root_htmls = ['index.html']
    
    # Process each HTML file BEFORE moving
    # We will write the updated content to the new locations
    for html in htmls:
        old_path = os.path.join(root, html)
        is_index = html.lower() in root_htmls
        new_path = os.path.join(root, html) if is_index else os.path.join(pages_dir, html)
        
        with open(old_path, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()
            
        # Refined path replacements
        img_prefix = "assets/images/" if is_index else "../assets/images/"
        
        for img in images:
            content = re.sub(r'src=["\']' + re.escape(img) + r'["\']', f'src="{img_prefix}{img}"', content, flags=re.IGNORECASE)
            content = re.sub(r'url\([\'"]?' + re.escape(img) + r'[\'"]?\)', f"url('{img_prefix}{img}')", content, flags=re.IGNORECASE)
            content = re.sub(r'href=["\']' + re.escape(img) + r'["\']', f'href="{img_prefix}{img}"', content, flags=re.IGNORECASE)

        for h in htmls:
            if h.lower() == html.lower(): 
                continue # don't modify self-references if any, or wait, self ref is fine if it stays same relative. But let's handle links
            
            # What is the target path relative to current file?
            target_is_index = h.lower() in root_htmls
            
            if is_index:
                # We are in root. Target is either root or pages/
                target_path = h if target_is_index else f"pages/{h}"
            else:
                # We are in pages/. Target is either root (../) or pages/ (./)
                target_path = f"../{h}" if target_is_index else h
                
            content = re.sub(r'href=["\']' + re.escape(h) + r'["\']', f'href="{target_path}"', content, flags=re.IGNORECASE)
        
        # Write to new path
        with open(new_path, 'w', encoding='utf-8') as f:
            f.write(content)
            
        # Delete old file if it was moved
        if not is_index and new_path != old_path:
            os.remove(old_path)
            
    # Move images
    for img in images:
        old_img = os.path.join(root, img)
        new_img = os.path.join(images_dir, img)
        if os.path.exists(old_img):
            shutil.move(old_img, new_img)

if __name__ == "__main__":
    main()
