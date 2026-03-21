from pathlib import Path


MAX_TOKEN_LENGTH = 17
DISALLOWED_TAGS = set((
    'Foreign',
    'Unknown',
    'Hashtag',
    'ScreenName',
    'Email',
    'URL',
))
SHORTENED_TAG_MAP = {
    'Noun': 'N',
    'Verb': 'V',
    'VerbPrefix': 'VP',
    'Adjective': 'AJ',
    'Determiner': 'D',
    'Modifier': 'M',
    'Adverb': 'AV',
    'Conjunction': 'C',
    'Exclamation': 'EX',
    'Josa': 'J',
    'PreEomi': 'EP',
    'Eomi': 'EM',
    'Suffix': 'S',
    'Punctuation': 'P',
    'Alpha': 'A',
    'Number': '#',
    'KoreanParticle': 'K',
}
BASE_DIR = Path(__file__).resolve().parent
DATA_ROOT = Path('/shared/datafiles')
NIS_PATH = DATA_ROOT / 'nis.csv'
