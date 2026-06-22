package com.tjufe.springboot.service.impl;

import com.hankcs.hanlp.HanLP;
import com.hankcs.hanlp.dictionary.stopword.CoreStopWordDictionary;
import com.hankcs.hanlp.seg.common.Term;
import com.tjufe.springboot.service.ScoringService;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.stream.Collectors;

@Service
public class ScoringServiceImpl implements ScoringService {

    @Value("${scoring.threshold.similarity:0.6}")
    private double similarityThreshold;

    @Override
    public double evaluateShortAnswer(String userAnswer, String standardAnswer) {
        if (userAnswer == null || standardAnswer == null) {
            return 0.0;
        }

        // 1. Tokenization & Preprocessing with HanLP
        List<String> userTokens = preprocess(userAnswer);
        List<String> standardTokens = preprocess(standardAnswer);

        // 2. Calculate Cosine Similarity
        return calculateCosineSimilarity(userTokens, standardTokens);
    }

    private List<String> preprocess(String text) {
        List<Term> termList = HanLP.segment(text);
        return termList.stream()
                .filter(term -> !CoreStopWordDictionary.contains(term.word)) // Remove stop words
                .map(term -> term.word.trim().toLowerCase()) // Normalize
                .filter(word -> !word.isEmpty() && !isPunctuation(word)) // Remove empty and punctuation
                .collect(Collectors.toList());
    }

    private boolean isPunctuation(String word) {
        // Simple regex for punctuation
        return word.matches("[\\p{P}\\p{S}]");
    }

    private double calculateCosineSimilarity(List<String> tokens1, List<String> tokens2) {
        Map<String, Integer> vector1 = getTermFrequencyMap(tokens1);
        Map<String, Integer> vector2 = getTermFrequencyMap(tokens2);

        Set<String> allTerms = new HashSet<>(vector1.keySet());
        allTerms.addAll(vector2.keySet());

        double dotProduct = 0.0;
        double norm1 = 0.0;
        double norm2 = 0.0;

        for (String term : allTerms) {
            int count1 = vector1.getOrDefault(term, 0);
            int count2 = vector2.getOrDefault(term, 0);

            dotProduct += count1 * count2;
            norm1 += count1 * count1;
            norm2 += count2 * count2;
        }

        if (norm1 == 0 || norm2 == 0) {
            return 0.0;
        }

        return dotProduct / (Math.sqrt(norm1) * Math.sqrt(norm2));
    }

    private Map<String, Integer> getTermFrequencyMap(List<String> tokens) {
        Map<String, Integer> map = new HashMap<>();
        for (String token : tokens) {
            map.put(token, map.getOrDefault(token, 0) + 1);
        }
        return map;
    }
}