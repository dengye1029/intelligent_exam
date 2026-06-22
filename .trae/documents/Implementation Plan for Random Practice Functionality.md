# Implement Random Practice Functionality

## 1. Backend Implementation

### 1.1 QuestionService Updates
- Add `getRandomQuestions(Integer count)` method to `QuestionService` interface.
- Implement `getRandomQuestions` in `QuestionServiceImpl` using MyBatis-Plus `orderByDesc("RAND()")` or custom SQL query to fetch random questions.

### 1.2 PracticeService Updates
- Add `createPractice(Long userId, String mode)` method to `PracticeService` interface.
- Implement `createPractice` in `PracticeServiceImpl`:
    - Create a new `Practice` entity with `mode="random"`, `userId`, `createdAt`.
    - Save the entity to generate `id`.
    - Call `questionService.getRandomQuestions(10)` (default 10 questions).
    - Initialize `AnswerRecord` entries for these questions (optional, or just return questions).
    - Return a DTO containing `practiceId` and the list of `Question` objects.

### 1.3 PracticeController Updates
- Add `POST /api/practices/start` endpoint.
    - Input: `{ "mode": "random" }` (expandable for filters later).
    - Logic: Call `practiceService.createPractice`.
    - Output: `{ "practiceId": 123, "questions": [...] }`.
- Add `POST /api/practices/{id}/submit` endpoint.
    - Input: `{ "questionId": 1, "answer": "A" }`.
    - Logic: 
        - Validate answer against `Question` (correct/incorrect).
        - Save/Update `AnswerRecord`.
        - Update `Practice` score if needed.
        - Add to `WrongBook` if incorrect.
    - Output: `{ "isCorrect": true, "correctAnswer": "A", "analysis": "..." }`.

## 2. Frontend Implementation

### 2.1 New View: PracticeDetail.vue
- Create `src/views/PracticeDetail.vue`.
- **UI Components**:
    - Header: Progress bar (e.g., "Question 3/10"), Quit button.
    - Content: Question display (reuse or copy logic from `ExamDetail.vue` but for single question view).
    - Footer: "Submit" button (for current question), "Next" button (after submit).
- **Logic**:
    - `onMounted`: Fetch practice data using `practiceId` from route params (if resuming) or use data passed via state (if creating new, but route param is safer). *Correction*: Better to just fetch questions by practice ID if not passed, or passed from creation. Let's assume creation returns data, and we store it in `pinia` or pass via route state, OR fetch by ID.
    - **Interactive Flow**:
        1. Show Q1.
        2. User selects answer -> Click "Submit".
        3. Call API to check answer.
        4. Show Result (Correct/Wrong + Analysis).
        5. Enable "Next" button.
        6. Repeat until last question.
        7. Show "Finish" button -> Go to Report.

### 2.2 Update Practice.vue
- Modify `startPractice` to call `POST /api/practices/start`.
- On success, redirect: `router.push({ name: 'PracticeDetail', params: { id: res.data.practiceId }, state: { questions: res.data.questions } })`.

### 2.3 New View: PracticeResult.vue
- Display summary: Score, Accuracy, Wrong Questions list.
- "Back to Practice Center" button.

## 3. Database Updates
- No schema changes required immediately if `AnswerRecord` and `Practice` tables are sufficient. `AnswerRecord` links `practice_id` (via `record_id`) and `question_id`.

## 4. Testing Plan
- Verify "Random" mode fetches different questions.
- Verify answer submission updates DB.
- Verify wrong questions are added to `wrong_book`.
