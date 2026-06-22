# Implement NLP-based Scoring for Short Answer Questions

## 1. Dependency Integration

* **Add Apache OpenNLP**: Add `opennlp-tools` (version 2.3.0 or later) to `pom.xml`.

* **Download Models**: Download pre-trained models for tokenization and sentence detection (e.g., `en-token.bin`, `en-sent.bin` for English or custom logic for Chinese if pre-trained models are scarce, likely using simple char-based tokenization or external HanLP if needed, but per request "Use Apache OpenNLP", we will stick to OpenNLP and implement basic Chinese support or standard English support as a base). *Note: Since OpenNLP Chinese models are less common out-of-the-box, we will implement a basic tokenizer for Chinese using OpenNLP interfaces or regex-based fallback for the MVP.*

## 2. Core NLP Service Implementation

* **Create** **`ScoringService`**:

  * **Tokenization**: Implement `tokenize(String text)` using OpenNLP `TokenizerME`.

  * **Keyword Extraction**: Implement `extractKeywords(String text)` (simple frequency-based or POS-based if POS model available).

  * **Similarity Calculation**: Implement `calculateCosineSimilarity(String text1, String text2)` based on token vectors.

## 3. Scoring Logic Enhancement

* **Refactor** **`PracticeController.submit`**:

  * Inject `ScoringService`.

  * **Switch by Question Type**:

    * `single`/`multi`/`judge`: Keep existing strict/set-based logic .

    * `short`: Call `ScoringService.evaluateShortAnswer(userAnswer, standardAnswer)`.

* **`evaluateShortAnswer`** **Logic**:

  * **Keyword Match**: Check coverage of key terms from standard answer in user answer (40% weight).

  * **Semantic Similarity**: Calculate cosine similarity of vector representations (60% weight).

  * **Threshold**: If score > 0.6 (configurable), mark as correct.

  * **Return**: `isCorrect` (boolean) and `score` (0-100% of full marks).

## 4. Configuration

* **Application Properties**: Add `scoring.threshold.similarity=0.6` and `scoring.threshold.keyword=0.5`.

##
