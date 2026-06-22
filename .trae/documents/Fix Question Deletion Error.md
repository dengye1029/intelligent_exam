# Fix Question Deletion Error (Constraint Violation)

## 1. Issue Analysis
* **Problem**: Deleting a question (`DELETE FROM question WHERE id=?`) fails with a 500 error when the question is referenced by foreign keys in `paper_question`, `answer_record`, or `wrong_book`.
* **Root Cause**: Database foreign key constraints prevent deletion of parent records while child records exist. The current implementation uses simple `removeById` without handling these dependencies.

## 2. Solution Strategy: Cascade Deletion (Logical)
Instead of relying on database-level `ON DELETE CASCADE` (which might be risky or require schema changes), we will implement a transactional **logical cascade deletion** in the `QuestionService`.

## 3. Implementation Steps

### 3.1 Refactor Service Layer
* **Modify** `QuestionService` interface:
  * Override `removeById` or create a new method `deleteQuestion(Long id)` to handle the full deletion logic.

* **Implement** `QuestionServiceImpl.deleteQuestion(Long id)`:
  * Add `@Transactional` annotation to ensure atomicity.
  * **Step 1**: Delete references in `paper_question` (Need `PaperQuestionMapper` or Service).
  * **Step 2**: Delete references in `answer_record` (Need `AnswerRecordMapper` or Service).
  * **Step 3**: Delete references in `wrong_book` (Need `WrongBookMapper` or Service).
  * **Step 4**: Delete the question itself using `baseMapper.deleteById(id)`.

### 3.2 Update Controller
* **Modify** `QuestionController.delete`:
  * Call the new `deleteQuestion` method.
  * Add `try-catch` block to handle any unexpected errors gracefully and return a clear error message to the frontend.

## 4. Verification
* **Test Case**:
  * Identify a question ID that is used in a paper or has answer records.
  * Call the delete API.
  * Verify 200 OK response.
  * Verify the question is gone from `question` table.
  * Verify related records are gone from `paper_question`, `answer_record`, and `wrong_book`.

## 5. Dependencies
* Need to ensure `PaperQuestionMapper`, `AnswerRecordMapper`, `WrongBookMapper` are available/injectable in `QuestionServiceImpl`.
