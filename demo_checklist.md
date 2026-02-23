# Demo Checklist

## Query 1: Basic Search

```bash
PYTHONPATH=src python -m exa_kit.cli.search "Anthropic Claude AI"
```

**Verify:**
- [ ] Numbered markdown list with titles, URLs, highlights
- [ ] Cost footer shows estimated cost and session total
- [ ] 3 results returned by default

## Query 2: Research Brief

```bash
PYTHONPATH=src python -m exa_kit.cli.note "What are the benefits of retrieval-augmented generation?"
```

**Verify:**
- [ ] Executive-style heading + paragraph + ### Sources section
- [ ] Citations are numbered with clickable links
- [ ] Cost footer present

## Query 3: Tweet-style Brief

```bash
PYTHONPATH=src python -m exa_kit.cli.note "Explain large language models" -s tweet
```

**Verify:**
- [ ] Output is 280 characters or fewer
- [ ] Contains inline URLs
- [ ] No heading or Sources section
