package com.tjufe.springboot.service;

import com.baomidou.mybatisplus.extension.service.IService;
import com.tjufe.springboot.common.Result;
import com.tjufe.springboot.entity.Paper;
import com.tjufe.springboot.entity.PaperQuestion;
import java.util.List;
import java.util.Map;

public interface PaperService extends IService<Paper> {
    Result createPaper(Paper paper, List<PaperQuestion> questions);

    Result updatePaper(Paper paper, List<PaperQuestion> questions);

    Result publishPaper(Long id);

    Result archivePaper(Long id);

    Result copyPaper(Long id);

    Map<String, Object> getPaperDetail(Long id);
}
