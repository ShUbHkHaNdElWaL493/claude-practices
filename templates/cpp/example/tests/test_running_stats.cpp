#include <gtest/gtest.h>

#include <stdexcept>
#include <vector>

#include "{{PKG}}/running_stats.hpp"

using {{PKG}}::RunningStats;

constexpr double TOLERANCE = 1e-12;

TEST(RunningStatsTest, EmptyStatsThrow) {
  const RunningStats running_stats;
  EXPECT_EQ(running_stats.sampleCount(), 0U);
  EXPECT_THROW((void)running_stats.mean(), std::logic_error);
  EXPECT_THROW((void)running_stats.variance(), std::logic_error);
}

TEST(RunningStatsTest, SingleSampleHasMeanButNoVariance) {
  RunningStats running_stats;
  running_stats.addSample(4.0);
  EXPECT_NEAR(running_stats.mean(), 4.0, TOLERANCE);
  EXPECT_THROW((void)running_stats.variance(), std::logic_error);
}

TEST(RunningStatsTest, MatchesKnownMeanAndVariance) {
  RunningStats running_stats;
  for (const double value : std::vector<double>{2, 4, 4, 4, 5, 5, 7, 9}) {
    running_stats.addSample(value);
  }
  EXPECT_EQ(running_stats.sampleCount(), 8U);
  EXPECT_NEAR(running_stats.mean(), 5.0, TOLERANCE);
  EXPECT_NEAR(running_stats.variance(), 32.0 / 7.0, TOLERANCE);
}

TEST(RunningStatsTest, IsStableForLargeOffsets) {
  RunningStats running_stats;
  for (const double value : std::vector<double>{1e9 + 4, 1e9 + 7, 1e9 + 13, 1e9 + 16}) {
    running_stats.addSample(value);
  }
  EXPECT_NEAR(running_stats.variance(), 30.0, 1e-6);
}

TEST(RunningStatsTest, ResetClearsState) {
  RunningStats running_stats;
  running_stats.addSample(1.0);
  running_stats.addSample(3.0);
  running_stats.reset();
  EXPECT_EQ(running_stats.sampleCount(), 0U);
  EXPECT_THROW((void)running_stats.mean(), std::logic_error);
}
