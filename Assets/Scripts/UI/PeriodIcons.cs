using System.Collections.Generic;
using UnityEngine;

namespace NaturalHistory.UI
{
    // The geological periods' round icons (an iconic organism on a disc in the period's chart
    // colour), shown in the encyclopedia's list and by the period's name at the top of the screen
    // (ClimateHud): Resources/UI/Periods/<GeologicalAge, lower case> (generated in Google Flow,
    // tools/encyclopedia/periods_raw). Null while a period has none.
    public static class PeriodIcons
    {
        private static readonly Dictionary<string, Texture2D> cache = new();

        public static Texture2D Get(string ageId)
        {
            if (string.IsNullOrEmpty(ageId)) return null;
            string path = "UI/Periods/" + ageId.ToLowerInvariant();
            if (!cache.TryGetValue(path, out var image)) cache[path] = image = Resources.Load<Texture2D>(path);
            return image;
        }
    }
}
