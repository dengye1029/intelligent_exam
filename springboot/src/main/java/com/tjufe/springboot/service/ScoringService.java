package com.tjufe.springboot.service;

public interface ScoringService {
    /**
     * Evaluate a short answer question.
     * 
     * @param userAnswer     The user's answer
     * @param standardAnswer The standard/correct answer
     * @return A score between 0.0 and 1.0
     */
    double evaluateShortAnswer(String userAnswer, String standardAnswer);
}