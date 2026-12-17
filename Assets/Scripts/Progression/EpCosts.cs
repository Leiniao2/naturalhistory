using NaturalHistory.Core;
using UnityEngine;

namespace NaturalHistory.Progression
{
    // EP prices grow with the periods, along the Fibonacci numbers a step every two periods, the
    // period between taking the mean of its neighbours: ×1 in the Ediacaran, ×1.5 in the Cambrian,
    // ×2, ×2.5, ×3, ×4, ×5, ×6.5, ×8, ×10.5, ×13, ×17 and ×21 in the Quaternary. Every price
    // (Functions and Behaviors items, evolving; not reproducing) is its base, the Ediacaran price,
    // times that; EP income grows by the same. The period is the one the game is in.
    public static class EpCosts
    {
        // The factor of the period (Ediacaran = 0): Fibonacci 1, 2, 3, 5, 8... at the even
        // periods, the mean of the two around it at the odd ones
        public static float FactorOf(int period)
        {
            if (period <= 0) return 1f;
            return period % 2 == 0 ? FibonacciOf(period / 2) : 0.5f * (FibonacciOf(period / 2) + FibonacciOf(period / 2 + 1));
        }

        // 1, 2, 3, 5, 8, 13, 21...
        private static long FibonacciOf(int step)
        {
            long a = 1, b = 1;
            for (int i = 0; i < step; i++) (a, b) = (b, a + b);
            return b;
        }

        public static float Factor => FactorOf(Period);

        public static int Of(int baseCost) => baseCost <= 0 ? baseCost : Mathf.Max(1, Mathf.RoundToInt(baseCost * Factor));

        public static int Period // the current one, Ediacaran = 0
        {
            get
            {
                var ages = AgeManager.Instance;
                if (ages == null) return 0;
                return (int)(ages.IsPresentDay ? GeologicalAge.Quaternary : ages.CurrentAge);
            }
        }
    }
}
