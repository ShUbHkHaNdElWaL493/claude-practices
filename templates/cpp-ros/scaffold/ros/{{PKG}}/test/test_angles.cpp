#include <gtest/gtest.h>

#include <cmath>

#include "{{PKG}}/angles.hpp"

using {{PKG}}::angle_diff;
using {{PKG}}::wrap_angle;

constexpr double kEps = 1e-12;

TEST(WrapAngle, LeavesInRangeValuesUnchanged) {
  EXPECT_NEAR(wrap_angle(0.0), 0.0, kEps);
  EXPECT_NEAR(wrap_angle(1.0), 1.0, kEps);
  EXPECT_NEAR(wrap_angle(-1.0), -1.0, kEps);
}

TEST(WrapAngle, PiMapsToMinusPi) {
  EXPECT_NEAR(wrap_angle(M_PI), -M_PI, kEps);
  EXPECT_NEAR(wrap_angle(-M_PI), -M_PI, kEps);
}

TEST(WrapAngle, WrapsMultipleTurns) {
  EXPECT_NEAR(wrap_angle(3.0 * M_PI), -M_PI, 1e-9);
  EXPECT_NEAR(wrap_angle(2.0 * M_PI + 0.5), 0.5, 1e-9);
  EXPECT_NEAR(wrap_angle(-2.0 * M_PI - 0.5), -0.5, 1e-9);
}

TEST(WrapAngle, ResultAlwaysInHalfOpenRange) {
  for (double a = -50.0; a <= 50.0; a += 0.37) {
    const double w = wrap_angle(a);
    EXPECT_GE(w, -M_PI);
    EXPECT_LT(w, M_PI);
  }
}

TEST(AngleDiff, TakesShortestWayAcrossSeam) {
  EXPECT_NEAR(angle_diff(M_PI - 0.1, -M_PI + 0.1), 0.2, 1e-9);
  EXPECT_NEAR(angle_diff(-M_PI + 0.1, M_PI - 0.1), -0.2, 1e-9);
}
