
import os
import re
from spellchecker import SpellChecker

def find_files(directory, extensions, ignore_files=None):
    """Finds all files with given extensions in a directory, ignoring specified files."""
    if ignore_files is None:
        ignore_files = []
    file_list = []
    for root, _, files in os.walk(directory):
        for file in files:
            filepath = os.path.join(root, file)
            if any(file.endswith(ext) for ext in extensions) and os.path.basename(filepath) not in ignore_files:
                file_list.append(filepath)
    return file_list

def extract_text_from_py(content):
    """Extracts comments and docstrings from Python code."""
    # Docstrings
    docstrings = re.findall(r'"""(.*?)"""', content, re.DOTALL)
    docstrings += re.findall(r"'''(.*?)'''", content, re.DOTALL)
    # Comments
    comments = re.findall(r'# (.*)', content)
    return ' '.join(docstrings) + ' '.join(comments)

def spell_check():
    """Performs a spell check on .md and .py files in the current directory."""
    spell = SpellChecker()
    # Add common technical terms and project-specific words to the dictionary
    known_words = [
        'gke', 'gcp', 'tpu', 'api', 'cli', 'proto', 'json', 'yaml', 'cpu', 'gpu', 'http', 'https', 'url', 'sdk', 'vm', 'vms',
        'addr', 'aiplatform', 'args', 'cannary', 'changelog', 'chipinfo', 'cla', 'coreinfo', 'corestate', 'dd', 'dev',
        'docstrings', 'doesn', 'fps', 'gibibytes', 'github', 'gpus', 'grpc', 'hbm', 'hlo', 'html', 'iam', 'importerror',
        'intro', 'iommu', 'isn', 'jax', 'keepachangelog', 'libtpu', 'll', 'llc', 'localhost', 'logdir', 'lookahead',
        'lookup', 'mbps', 'ml', 'mm', 'numpy', 'opensource', 'org', 'pci', 'pid', 'pids', 'profiler', 'py',
        'pylint', 'pypi', 'pyproject', 'pytorch', 'pytype', 'randn', 'readthedocs', 'regex', 'renderable', 'rtt',
        'runtime', 'segfault', 'segfaulted', 'segfaults', 'shouldn', 'sigsegv', 'str', 'symlink', 'tcp', 'tensorboard',
        'tensorboardexperiment', 'tensorcore', 'todo', 'tokenize', 'toml', 'tpus', 'tpuz', 'ui', 'uploader', 'uri',
        'utc', 'utf', 'vertexai', 'vfio', 'wcromar', 'www', 'xla', 'yyyy'
    ]
    spell.word_frequency.load_words(known_words)

    misspelled_words = {}
    files_to_check = find_files('.', ['.md', '.py'], ignore_files=['spell_check_report.md'])

    for filepath in files_to_check:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
            content = f.read()

        text_to_check = ''
        if filepath.endswith('.md'):
            # For Markdown, also remove code blocks to avoid checking code
            content = re.sub(r'```.*?```', '', content, flags=re.DOTALL)
            text_to_check = content
        elif filepath.endswith('.py'):
            text_to_check = extract_text_from_py(content)

        # Tokenize words, convert to lowercase, and ignore non-alpha words
        words = re.findall(r'\b[a-z]+\b', text_to_check.lower())

        misspelled = spell.unknown(words)

        for word in misspelled:
            if word not in misspelled_words:
                misspelled_words[word] = set()
            misspelled_words[word].add(filepath)

    return misspelled_words

def generate_report(errors, report_file):
    """Generates a Markdown report of spelling errors."""
    with open(report_file, 'w', encoding='utf-8') as f:
        f.write("# Spell Check Report\n\n")
        f.write("This report lists all unique potential spelling errors found in the repository's Markdown and Python files.\n\n")
        if errors:
            f.write("## Errors\n\n")
            f.write("| Misspelled Word | File Path |\n")
            f.write("|---|---|\n")
            for word, files in sorted(errors.items()):
                for file_path in sorted(list(files)):
                    f.write(f"| {word} | {file_path} |\n")
        else:
            f.write("No spelling errors found.\n")

if __name__ == "__main__":
    errors = spell_check()
    generate_report(errors, 'spell_check_report.md')
    print("Spell check complete. Report generated in spell_check_report.md")
