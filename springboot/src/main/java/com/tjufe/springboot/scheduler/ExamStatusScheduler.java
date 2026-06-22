package com.tjufe.springboot.scheduler;

import com.tjufe.springboot.service.ExamService;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

@Component
public class ExamStatusScheduler {

    @Autowired
    private ExamService examService;

    @Scheduled(fixedDelay = 5000)
    public void refreshExamStatus() {
        examService.refreshExamStatusForActiveExams();
    }
}
