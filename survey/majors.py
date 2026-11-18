"""Options for the 'major' question on the AboutYou page (type-to-filter drop-down).

DRAFT, written from memory on 2026-11-13: GSU's catalog site blocked automated download.
Check it against "GSU Programs of Study" in the 2026-2027 Undergraduate Catalog
(https://catalogs.gsu.edu/content.php?catoid=46&navoid=5769) and edit freely: one major per
line, any order (the list is sorted when shown). 'Undecided' and 'Other' are added automatically.
Changing this list does not affect data already collected: the chosen text is stored as-is.
"""

GSU_MAJORS = [
    'Accounting',
    'Actuarial Science',
    'Africana Studies',
    'Anthropology',
    'Applied Linguistics',
    'Art and Design',
    'Art Education',
    'Art History',
    'Biology',
    'Birth Through Five',
    'Chemistry',
    'Communication',
    'Computer Information Systems',
    'Computer Science',
    'Criminal Justice',
    'Data Science',
    'Early Childhood and Elementary Education',
    'Economics',
    'English',
    'Environmental Science',
    'Exercise Science',
    'Film and Media',
    'Finance',
    'Geosciences',
    'History',
    'Hospitality Administration',
    'Human Learning and Development',
    'Interdisciplinary Studies',
    'Journalism',
    'Management',
    'Marketing',
    'Mathematics',
    'Middle Level Education',
    'Modern Language and Culture',
    'Music',
    'Neuroscience',
    'Nursing',
    'Nutrition',
    'Philosophy',
    'Physics',
    'Political Science',
    'Psychology',
    'Public Health',
    'Public Policy',
    'Real Estate',
    'Religious Studies',
    'Respiratory Therapy',
    'Risk Management and Insurance',
    'Social Work',
    'Sociology',
    'Special Education',
    'Sports Administration',
    'Theatre',
    "Women's, Gender, and Sexuality Studies",
]

UNDECIDED = 'Undecided'
OTHER = 'Other'

MAJOR_OPTIONS = sorted(set(GSU_MAJORS), key=str.lower) + [UNDECIDED, OTHER]
