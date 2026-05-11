import random

from konlpy.tag import Okt  # type: ignore

from .utils import (
    get_sql,
    get_connection,
    load_nis,
    calc_levenshtein,
)
from .constants import (
    MAX_TOKEN_LENGTH,
    DISALLOWED_TAGS,
    SHORTENED_TAG_MAP,
)


class Chat:

    def __init__(self,
                 posting_limit: int = 256,
                 answer_limit: int = 32,
                 ):
        self.posting_limit = posting_limit
        self.answer_limit = answer_limit
        self.okt = Okt()
        self.nis = load_nis()
        self.tokenize("토크나이저 초기화")
        self.connection = get_connection()
        self.cursor = self.connection.cursor()

    def tokenize(self, text: str) -> list[str]:
        poses = self.okt.pos(text.strip(), norm=True, stem=True)
        terms = []
        for morph, tag in poses:
            if tag in DISALLOWED_TAGS:
                continue
            elif tag == 'Alpha':
                morph = morph.lower()
            morph = morph[:MAX_TOKEN_LENGTH]
            tag = SHORTENED_TAG_MAP[tag]
            term = f'{morph}/{tag}'
            terms.append(term)
        return terms

    def reply(self, query: str) -> str:

        # 검색
        query_terms = self.tokenize(query)
        query_terms_filtered = [
            term for term in query_terms
            if term not in self.nis
        ]
        tids = self.get_tids_from_terms(query_terms_filtered)
        dids = self.search_dids_from_tids(tids)
        qa_pairs = self.get_qa_pairs_from_dids(dids)

        # 점수 계산
        candidates = []
        for question, answer in qa_pairs:
            distance = calc_levenshtein(question, ' '.join(query_terms))
            candidates.append((distance, question, answer))
        candidates = sorted(candidates, key=lambda x: x[0])

        # 디버깅, 채점용
        query_termset = set(query_terms)
        details = []
        for distance, question, answer in candidates:
            question_termset = set(question.split())
            common_termset = query_termset & question_termset
            details.append([distance, common_termset, question, answer])
        self._debug_details = details
        self._debug_query_terms = query_terms

        # 정답 선택
        candidates = candidates[:self.answer_limit]
        answers = [answer for _, _, answer in candidates]
        if answers:
            answer = random.choice(answers)
        else:
            answer = ""

        return answer

    def get_tids_from_terms(self, terms: list[str]) -> list[int]:
        if not terms:
            return []
        # TODO: 여기를 자유롭게 수정
        # ====================
        self._query_length = len(' '.join(terms))
        if not hasattr(self, '_sql_select_terms_bulk'):
            self._sql_select_terms_bulk = get_sql('select-terms-bulk')
        sql = self._sql_select_terms_bulk
        self.cursor.execute(sql, (terms,))
        rows = self.cursor.fetchall()
        tids = [row[0] for row in rows]
        # ====================
        return tids

    def search_dids_from_tids(self, tids: list[int]) -> list[int]:
        if not tids:
            return []
        dids = []
        # TODO: 여기를 자유롭게 수정
        # 단, posting limit 값을 여기서 임의로 변경할 경우 0점 처리될 수 있음
        # ====================
        if not hasattr(self, '_sql_select_ranked_dids'):
            self._sql_select_ranked_dids = get_sql('select-ranked-dids')
        sql = self._sql_select_ranked_dids
        self.cursor.execute(sql, (
            tids,
            self.posting_limit,
            getattr(self, '_query_length', 0),
            self.posting_limit,
        ))
        rows = self.cursor.fetchall()
        dids = [row[0] for row in rows]
        # ====================
        return dids

    def get_qa_pairs_from_dids(self, dids: list[int]) -> list[tuple[str, str]]:
        if not dids:
            return []
        qa_pairs = []
        # TODO: 여기를 자유롭게 수정
        # ====================
        unique_dids = list(dict.fromkeys(dids))
        if not hasattr(self, '_sql_select_documents_bulk'):
            self._sql_select_documents_bulk = get_sql('select-documents-bulk')
        sql = self._sql_select_documents_bulk
        self.cursor.execute(sql, (unique_dids,))
        rows = self.cursor.fetchall()
        documents = {
            did: (question, answer)
            for did, question, answer in rows
        }
        qa_pairs = [
            documents[did]
            for did in dids
            if did in documents
        ]
        # ====================
        return qa_pairs
