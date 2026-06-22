package com.tjufe.springboot.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.Exam;
import java.util.Map;

public interface ExamService extends IService<Exam> {
    Map<String, Object> getExamDetail(Long id);

    Result submitExam(Long id, Long userId, Map<Long, String> answers);

    Map<String, Object> getExamStats(Long id);

    Map<String, Object> getExamScoreData(Long id);

    Map<String, Object> getStudentExamStatus(Long userId);

    Map<String, Object> getExamResult(Long examId, Long userId);

    Result cancelExam(Long id, Long userId, String userRole);

    Result getManualGradingRecords(Long examId, Long teacherId);

    Result getManualGradingDetail(Long examId, Long recordId, Long teacherId);

    Result saveManualGrading(Long examId, Long recordId, Long teacherId, Map<Long, Integer> shortQuestionScores);

    boolean autoEndExamIfReady(Long examId);

    void refreshExamStatusForActiveExams();
}
