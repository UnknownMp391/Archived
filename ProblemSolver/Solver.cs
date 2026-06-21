namespace Solver;

using System.Collections.Concurrent;

public class DetectiveSolver<T>(int questionCount, T[] options)
{
    private readonly int questionCount = questionCount;
    private readonly T[] options = options;
    private readonly List<Func<T[], bool>> rules = [];

    public void AddRule(Func<T[], bool> rule) => rules.Add(rule);
    
    public List<T[]> SolveParallel(bool showProgress = false)
    {
        var solutions = new ConcurrentBag<T[]>();
        long totalCombinations = (long)Math.Pow(options.Length, questionCount);
        long processed = 0;
        
        Parallel.For(0L, totalCombinations, () => new T[questionCount], 
            (i, state, buffer) =>
            {
                long temp = i;
                for (int j = 0; j < questionCount; j++)
                {
                    buffer[j] = options[temp % options.Length];
                    temp /= options.Length;
                }
                
                if (ValidateAllRules(buffer))
                {
                    solutions.Add([.. buffer]); // 必须复制一份
                }
                
                if (showProgress && Interlocked.Increment(ref processed) % 100000 == 0)
                {
                    Console.Write($"\r进度: {processed * 100.0 / totalCombinations:F1}%");
                }
                
                return buffer;
            },
            _ => { });
        
        return [.. solutions];
    }
    
    private bool ValidateAllRules(T[] answers)
    {
        foreach (var rule in rules)
        {
            if (!rule(answers)) return false;
        }
        return true;
    }
}