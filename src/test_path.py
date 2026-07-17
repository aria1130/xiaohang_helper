from pathlib import Path

src_dir = Path(__file__).resolve().parent
print(f'src_dir: {src_dir}')

project_root = src_dir.parent
print(f'project_root: {project_root}')

raw_dir = project_root / 'data'
print(f'raw_dir: {raw_dir}')
print(f'exists: {raw_dir.exists()}')
print(f'is_dir: {raw_dir.is_dir()}')

files = list(raw_dir.glob('*.md'))
print(f'md files found: {len(files)}')
for f in files:
    print(f'  - {f.name}')

if files:
    content = files[0].read_text(encoding='utf-8')
    print(f'\nFirst file content (first 200 chars):')
    print(content[:200])
