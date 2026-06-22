# Implement Advanced Chinese NLP Scoring Plan

## 1. Dependency Updates

* **Add HanLP Dependency**: Add `com.hankcs:hanlp:portable-1.8.4` to `pom.xml` for robust Chinese tokenization and stop-word filtering.

* **Keep OpenNLP**: Retain OpenNLP for English support if needed, but prioritize HanLP for Chinese context.

## 2. Refactor ScoringServiceImpl

* **Implement Preprocessing**:

  * **Tokenization**: Use `HanLP.segment()` to split Chinese text into words.

  * **Stop Word Removal**: Filter out common stop words (e.g., "的", "是", "了", punctuation) using `CoreStopWordDictionary` or a custom list.

  * **Normalization**: Convert to lower case and remove special characters.

* **Enhance Similarity Algorithm**:

  * **Cosine Similarity**: Keep the existing vector-based logic but feed it with the *cleaned* token list.

  * **Keyword Coverage**: Add a check to ensure critical keywords from the standard answer are present (optional but recommended for accuracy).

  * **Synonym Expansion** (Optional/Advanced): Use HanLP's `CoreSynonymDictionary` to normalize synonyms before vectorization (e.g., "核心" vs "重要").

## 3. Configuration & Thresholds

* **Adjust Threshold**: Update `application.properties` to fine-tune `scoring.threshold.similarity` (e.g., set to 0.7 after better tokenization).

## 4. Testing

* **Update Unit Tests**: Modify `ScoringServiceTest` to include specific Chinese cases:

  * "启动类的注解" vs "启动类注解" (Stop word "的" should be ignored).

  * "Spring Boot的核心" vs "SpringBoot核心" (Normalization).

