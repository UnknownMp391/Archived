namespace Utils;

using Define;

public static class CombinationGenerator
{
    public static IEnumerable<T[]> GenerateCombinations<T>(int length, T[] items)
    {
        if (length == 1)
        {
            foreach (T item in items)
            {
                yield return new[] { item }; // 直接返回单元素数组
            }
        }
        else
        {
            foreach (T item in items)
            {
                foreach (T[] subCombination in GenerateCombinations(length - 1, items))
                {
                    // 使用 LINQ 的 Append 并转换为数组
                    yield return subCombination.Append(item).ToArray();
                }
            }
        }
    }
}

public static class Util
{
    static public Answers GetLeastFrequentOption(Answers[] answers)
    {
        var counts = new Dictionary<Answers, int>
        {
            [Answers.A] = answers.Count(c => c == Answers.A),
            [Answers.B] = answers.Count(c => c == Answers.B),
            [Answers.C] = answers.Count(c => c == Answers.C),
            [Answers.D] = answers.Count(c => c == Answers.D),
        };
        
        return counts.OrderBy(x => x.Value).First().Key;
    }

    static public int GetMaxMinDifference(Answers[] answers)
    {
        var counts = new Dictionary<Answers, int>
        {
            [Answers.A] = answers.Count(c => c == Answers.A),
            [Answers.B] = answers.Count(c => c == Answers.B),
            [Answers.C] = answers.Count(c => c == Answers.C),
            [Answers.D] = answers.Count(c => c == Answers.D),
        };
        
        int max = counts.Values.Max();
        int min = counts.Values.Min();
        return max - min;
    }
}