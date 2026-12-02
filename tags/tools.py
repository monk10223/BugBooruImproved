def parse_tags(raw):
    tags = []
    for t in raw.split(','):
        tag = t.lower().strip()
        if tag and tag not in tags:
            tags.append(tag)
    return tags