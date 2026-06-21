using System.Diagnostics;
using Define;
using Solver;
using Utils;

var choice = new[] { Answers.A, Answers.B, Answers.C, Answers.D };

var combinations = CombinationGenerator.GenerateCombinations(3, choice);


var solver = new DetectiveSolver<Answers>(10, choice);

solver.AddRule(answers => // 1
    answers[0] switch
    {
        Answers.A => true,
        Answers.B => true,
        Answers.C => true,
        Answers.D => true,
        _ => throw new NotImplementedException(),
    }
);

solver.AddRule(answers => // 2
    answers[1] switch
    {
        Answers.A => answers[4] == Answers.C,
        Answers.B => answers[4] == Answers.D,
        Answers.C => answers[4] == Answers.A,
        Answers.D => answers[4] == Answers.B,
        _ => throw new NotImplementedException(),
    }
);

solver.AddRule(answers => // 3
    answers[2] switch
    {
        Answers.A =>
            answers[2] != answers[5] &&
            answers[2] != answers[1] &&
            answers[2] != answers[3],
        Answers.B =>
            answers[5] != answers[2] &&
            answers[5] != answers[1] &&
            answers[5] != answers[3],
        Answers.C =>
            answers[1] != answers[2] &&
            answers[1] != answers[5] &&
            answers[1] != answers[3],
        Answers.D =>
            answers[3] != answers[2] &&
            answers[3] != answers[5] &&
            answers[3] != answers[1],
        _ => throw new NotImplementedException()
    }
);


solver.AddRule(answers => // 4
    answers[3] switch
    {
        Answers.A => answers[0] == answers[4],
        Answers.B => answers[1] == answers[6],
        Answers.C => answers[0] == answers[8],
        Answers.D => answers[5] == answers[9],
        _ => throw new NotImplementedException(),
    }
);

solver.AddRule(answers => // 5
    answers[4] switch
    {
        Answers.A => answers[7] == Answers.A,
        Answers.B => answers[3] == Answers.B,
        Answers.C => answers[8] == Answers.C,
        Answers.D => answers[6] == Answers.D,
        _ => throw new NotImplementedException(),
    }
);

solver.AddRule(answers => // 6
    answers[5] switch
    {
        Answers.A => answers[1] == answers[7] && answers[3] == answers[7],
        Answers.B => answers[0] == answers[7] && answers[5] == answers[7],
        Answers.C => answers[2] == answers[7] && answers[9] == answers[7],
        Answers.D => answers[4] == answers[7] && answers[8] == answers[7],
        _ => throw new NotImplementedException(),
    }
);

solver.AddRule(answers => Util.GetLeastFrequentOption(answers) == answers[6]); // 7

solver.AddRule(answers => // 8
    answers[7] switch
    {
        Answers.A => answers[0] switch {
            Answers.A => answers[6] != Answers.B,
            Answers.B => answers[6] != Answers.A && answers[6] != Answers.C,
            Answers.C => answers[6] != Answers.B && answers[6] != Answers.D,
            Answers.D => answers[6] != Answers.C,
            _ => throw new NotImplementedException()
        },
        Answers.B => answers[0] switch {
            Answers.A => answers[4] != Answers.B,
            Answers.B => answers[4] != Answers.A && answers[4] != Answers.C,
            Answers.C => answers[4] != Answers.B && answers[4] != Answers.D,
            Answers.D => answers[4] != Answers.C,
            _ => throw new NotImplementedException()
        },
        Answers.C => answers[0] switch {
            Answers.A => answers[1] != Answers.B,
            Answers.B => answers[1] != Answers.A && answers[1] != Answers.C,
            Answers.C => answers[1] != Answers.B && answers[1] != Answers.D,
            Answers.D => answers[1] != Answers.C,
            _ => throw new NotImplementedException()
        },
        Answers.D => answers[0] switch {
            Answers.A => answers[9] != Answers.B,
            Answers.B => answers[9] != Answers.A && answers[9] != Answers.C,
            Answers.C => answers[9] != Answers.B && answers[9] != Answers.D,
            Answers.D => answers[9] != Answers.C,
            _ => throw new NotImplementedException()
        },
        _ => throw new NotImplementedException(),
    }
);

solver.AddRule(answers => // 9
    answers[8] switch
    {
        Answers.A => answers[0] == answers[5] != (answers[4] == answers[5]),
        Answers.B => answers[0] == answers[5] != (answers[4] == answers[9]),
        Answers.C => answers[0] == answers[5] != (answers[4] == answers[1]),
        Answers.D => answers[0] == answers[5] != (answers[4] == answers[8]),
        _ => throw new NotImplementedException(),
    }
);

solver.AddRule(answers => // 10
    answers[9] switch
    {
        Answers.A => Util.GetMaxMinDifference(answers) == 3,
        Answers.B => Util.GetMaxMinDifference(answers) == 2,
        Answers.C => Util.GetMaxMinDifference(answers) == 4,
        Answers.D => Util.GetMaxMinDifference(answers) == 1,
        _ => throw new NotImplementedException(),
    }
);

/*
// 第1题：这道题的答案是：（无特殊约束，任何答案都可以）
solver.AddRule(answers => true);

// 第2题：第5题的答案是...
solver.AddRule(answers => 
    answers[1] switch
    {
        Answers.A => answers[4] == Answers.C,
        Answers.B => answers[4] == Answers.D, 
        Answers.C => answers[4] == Answers.A,
        Answers.D => answers[4] == Answers.B,
        _ => false
    }
);

// 第3题：以下选项中哪一题的答案与其他三项不同
solver.AddRule(answers => 
    answers[2] switch
    {
        // 第3题与其他三项不同（第2、4、6题答案相同且与第3题不同）
        Answers.A => answers[1] == answers[3] && answers[3] == answers[5] && answers[2] != answers[1],
        // 第6题与其他三项不同（第2、3、4题答案相同且与第6题不同）
        Answers.B => answers[1] == answers[2] && answers[2] == answers[3] && answers[5] != answers[1],
        // 第2题与其他三项不同（第3、4、6题答案相同且与第2题不同）
        Answers.C => answers[2] == answers[3] && answers[3] == answers[5] && answers[1] != answers[2],
        // 第4题与其他三项不同（第2、3、6题答案相同且与第4题不同）
        Answers.D => answers[1] == answers[2] && answers[2] == answers[5] && answers[3] != answers[1],
        _ => false
    }
);

// 第4题：以下选项中哪两题的答案相同
solver.AddRule(answers => 
    answers[3] switch
    {
        Answers.A => answers[0] == answers[4],  // 第1题和第5题相同
        Answers.B => answers[1] == answers[6],  // 第2题和第7题相同
        Answers.C => answers[0] == answers[8],  // 第1题和第9题相同
        Answers.D => answers[5] == answers[9],  // 第6题和第10题相同
        _ => false
    }
);

// 第5题：以下选项中哪一题的答案与本题相同
solver.AddRule(answers => 
    answers[4] switch
    {
        // 注意：这里比较的是答案的值，不是选项字母！
        Answers.A => answers[7] == answers[4],  // 第8题答案与第5题相同
        Answers.B => answers[3] == answers[4],   // 第4题答案与第5题相同
        Answers.C => answers[8] == answers[4],  // 第9题答案与第5题相同
        Answers.D => answers[6] == answers[4],  // 第7题答案与第5题相同
        _ => false
    }
);

// 第6题：以下选项中哪两题的答案与第8题相同
solver.AddRule(answers => 
    answers[5] switch
    {
        Answers.A => answers[1] == answers[7] && answers[3] == answers[7],  // 第2、4题与第8题相同
        Answers.B => answers[0] == answers[7] && answers[5] == answers[7],  // 第1、6题与第8题相同
        Answers.C => answers[2] == answers[7] && answers[9] == answers[7],  // 第3、10题与第8题相同
        Answers.D => answers[4] == answers[7] && answers[8] == answers[7],  // 第5、9题与第8题相同
        _ => false
    }
);

// 第7题：被选中次数最少的选项字母
solver.AddRule(answers => 
    answers[6] switch
    {
        Answers.A => Util.GetLeastFrequentOption(answers) == Answers.C,
        Answers.B => Util.GetLeastFrequentOption(answers) == Answers.B, 
        Answers.C => Util.GetLeastFrequentOption(answers) == Answers.A,
        Answers.D => Util.GetLeastFrequentOption(answers) == Answers.D,
        _ => false
    }
);

// 第8题：哪一题的答案与第1题的答案在字母中不相邻
solver.AddRule(answers => 
{
    static bool AreAdjacent(char a, char b) => Math.Abs(a - b) == 1;
    
    return answers[7] switch
    {
        Answers.A => !AreAdjacent(answers[0], answers[6]),  // 第7题与第1题不相邻
        Answers.B => !AreAdjacent(answers[0], answers[4]),  // 第5题与第1题不相邻
        Answers.C => !AreAdjacent(answers[0], answers[1]),  // 第2题与第1题不相邻
        Answers.D => !AreAdjacent(answers[0], answers[9]),  // 第10题与第1题不相邻
        _ => false
    };
});

// 第9题：两个条件的真假性相反
solver.AddRule(answers => 
{
    bool condition1 = answers[0] == answers[5];  // "第1题与第6题的答案相同"
    
    bool condition2 = answers[8] switch
    {
        Answers.A => answers[5] == answers[4],  // 第6题与第5题答案相同
        Answers.B => answers[9] == answers[4],  // 第10题与第5题答案相同
        Answers.C => answers[1] == answers[4],  // 第2题与第5题答案相同
        Answers.D => answers[8] == answers[4],  // 第9题与第5题答案相同
        _ => false
    };
    
    // 两个条件的真假性相反
    return condition1 != condition2;
});

// 第10题：ABCD出现次数最多与最少者的差
solver.AddRule(answers => 
    answers[9] switch
    {
        Answers.A => Util.GetMaxMinDifference(answers) == 3,
        Answers.B => Util.GetMaxMinDifference(answers) == 2,
        Answers.C => Util.GetMaxMinDifference(answers) == 4, 
        Answers.D => Util.GetMaxMinDifference(answers) == 1,
        _ => false
    }
);*/

var sw = Stopwatch.StartNew();
var solutions = solver.SolveParallel(true);
sw.Stop();



Console.WriteLine($"\n找到 {solutions.Count} 个解, 用时 {sw.Elapsed.TotalMilliseconds:F2} ms");
foreach (var solution in solutions)
{
    Console.WriteLine(string.Join("", solution));
}