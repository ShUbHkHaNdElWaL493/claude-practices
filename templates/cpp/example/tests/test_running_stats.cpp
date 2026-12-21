#include <gtest/gtest.h>

#include <stdexcept>
#include <vector>

#include "{{PKG}}/running_stats.hpp"

using {{PKG}}::RunningStats;

constexpr double TOLERANCE = 1e-12;

TEST(RunningStatsTest, MatchesKnownMeanAndVariance) {
  RunningStats running_stats;
  for (const double value : std::vector<double>{2, 4, 4, 4, 5, 5, 7, 9}) {
    running_stats.addSample(value);
  }
  EXPECT_NEAR(running_stats.mean(), 5.0, TOLERANCE);
  EXPECT_NEAR(running_stats.variance(), 32.0 / 7.0, TOLERANCE);
}

TEST(RunningStatsTest, EmptyStatsThrow) {
  const RunningStats running_stats;
  EXPECT_THROW((void)running_stats.mean(), std::logic_error);
}
