# 코딩테스트

백준 **95문제** (C++) · 프로그래머스 **6문제** (C++)
//풀었지만 이곳에 없는 문제들이 많음

| 저장소 | 내용 |
|---|---|
| [baek_joon](https://github.com/8t-truck/baek_joon) | 백준 풀이 |
| [programmers](https://github.com/8t-truck/programmers) | 프로그래머스 풀이 |

## 유형별 문제 수

| 유형 | 문제 수 |
|---|---:|
| 그래프 탐색 (DFS·BFS) | 18 |
| 동적 계획법 | 15 |
| 완전 탐색·백트래킹 | 14 |
| 수학·문자열·구현 | 14 |
| 누적 합·투 포인터·이분 탐색 | 12 |
| 자료구조 | 11 |
| 정렬 | 6 |
| 최단 경로·그래프 | 5 |

## 다시 볼 문제

풀이 코드보다 막힌 이유를 남깁니다.

| 날짜 | 문제 | 유형 | 막힌 점과 배운 점 |
|---|---|---|---|
| 2026-12-28 | [16236 아기상어](./백준/16236_babyshark.cpp) | 그래프 탐색 (DFS·BFS) | 1. 거리가 같은 목표지점시 우선순위(탐색방향의 순서가 최종 위치의 순서 보장x) 2.거리를 측정하는 BFS(dist[nc][nr] = dist[cc][cr] + 1) 너무 중요하고 이 코드는 정답이 아니다. 1번 문제를 해결하지 못하였다 |
| 2026-12-28 | [16236 아기 상어](./백준/16236_babyshark.cpp) | 그래프 탐색 (DFS·BFS) | 드디어 풀었다.. 안보고 다시 푸니까 뿌듯하군. 괄목할 점은 auto [ 변수, 변수, ...] 형식으로 선언을 하고 우선순위 큐의 pair를 받는 다는 것이고 tuple을 사용하면 거리와 위치를 동시에 사용해야하는 것을 처리하기 매우 편하다는 것. 배울 것이 매우 많은 문제이다. bfs+거리/ 먹이를 먹는 우선순위 등등 |

## 백준

번호를 누르면 풀이 코드로 이동합니다.

**그래프 탐색 (DFS·BFS)**

[1012](https://github.com/8t-truck/baek_joon/blob/main/1012_cabbage.cpp) · [1260](https://github.com/8t-truck/baek_joon/blob/main/1260_DFS_BFS.cpp) · [1325](https://github.com/8t-truck/baek_joon/blob/main/1325_effective_hack.cpp) · [1743](https://github.com/8t-truck/baek_joon/blob/main/1743_run_from_garbage.cpp) · [2178](https://github.com/8t-truck/baek_joon/blob/main/2178_maze_navigation.cpp) · [2573](https://github.com/8t-truck/baek_joon/blob/main/2573_iceberg.cpp) · [2606](https://github.com/8t-truck/baek_joon/blob/main/2606_virus.cpp) · [7569](https://github.com/8t-truck/baek_joon/blob/main/7569_tomato.cpp) · [7576](https://github.com/8t-truck/baek_joon/blob/main/7576_tomato.cpp) · [10026](https://github.com/8t-truck/baek_joon/blob/main/10026_color_blindness.cpp) · [11724](https://github.com/8t-truck/baek_joon/blob/main/11724_connected_components.cpp) · [11725](https://github.com/8t-truck/baek_joon/blob/main/11725_find_root_node.cpp) · [14940](https://github.com/8t-truck/baek_joon/blob/main/14940_easy_short_cut.cpp) · [16236](./백준/16236_babyshark.cpp) · [16953](https://github.com/8t-truck/baek_joon/blob/main/16953_AtoB.cpp) · [21736](https://github.com/8t-truck/baek_joon/blob/main/21736_I_need_friends.cpp) · [24479](https://github.com/8t-truck/baek_joon/blob/main/24479_algorithm_study.cpp) · [24480](https://github.com/8t-truck/baek_joon/blob/main/24480_algorithm_class.cpp)

**최단 경로·그래프**

[1446](https://github.com/8t-truck/baek_joon/blob/main/1446_short_cut.cpp) · [1504](https://github.com/8t-truck/baek_joon/blob/main/1504_specialized_short_cut.cpp) · [1753](https://github.com/8t-truck/baek_joon/blob/main/1753_short_cut.cpp) · [1916](https://github.com/8t-truck/baek_joon/blob/main/1916_get_min_cost.cpp) · [2211](https://github.com/8t-truck/baek_joon/blob/main/2211_network_reconnect.cpp)

**동적 계획법**

[1003](https://github.com/8t-truck/baek_joon/blob/main/1003_fibonacci.cpp) · [1149](https://github.com/8t-truck/baek_joon/blob/main/1149_RGB_street.cpp) · [1463](https://github.com/8t-truck/baek_joon/blob/main/1463_make_one.cpp) · [1958](https://github.com/8t-truck/baek_joon/blob/main/1958_LCS_3.cpp) · [2096](https://github.com/8t-truck/baek_joon/blob/main/2096_down_stair.cpp) · [2579](https://github.com/8t-truck/baek_joon/blob/main/2579_up_stairs.cpp) · [2775](https://github.com/8t-truck/baek_joon/blob/main/2775_king_of_apart.cpp) · [9095](https://github.com/8t-truck/baek_joon/blob/main/9095_sum_123.cpp) · [9461](https://github.com/8t-truck/baek_joon/blob/main/9461_wave_arrangement.cpp) · [9465](https://github.com/8t-truck/baek_joon/blob/main/9465_sticker.cpp) · [11053](https://github.com/8t-truck/baek_joon/blob/main/11053_longest_section_perm%28DFSversion%29.cpp) · [11726](https://github.com/8t-truck/baek_joon/blob/main/11726_2xN_tiling.cpp) · [12841](https://github.com/8t-truck/baek_joon/blob/main/12841_jungbodae_climb.cpp) · [14501](https://github.com/8t-truck/baek_joon/blob/main/14501_retire.cpp) · [17626](https://github.com/8t-truck/baek_joon/blob/main/17626_four_squares.cpp)

**완전 탐색·백트래킹**

[1018](https://github.com/8t-truck/baek_joon/blob/main/1018_paint_chess.cpp) · [1436](https://github.com/8t-truck/baek_joon/blob/main/1436_director_shom.cpp) · [1759](https://github.com/8t-truck/baek_joon/blob/main/1759_make_password.cpp) · [9663](https://github.com/8t-truck/baek_joon/blob/main/9663_N_Queen.cpp) · [14888](https://github.com/8t-truck/baek_joon/blob/main/14888_insert_operator.cpp) · [15649](https://github.com/8t-truck/baek_joon/blob/main/15649_N_and_M_1.cpp) · [15650](https://github.com/8t-truck/baek_joon/blob/main/15650_N_and_M_2.cpp) · [15651](https://github.com/8t-truck/baek_joon/blob/main/15651_N_and_M.cpp) · [15652](https://github.com/8t-truck/baek_joon/blob/main/15652_N_and_M.cpp) · [15654](https://github.com/8t-truck/baek_joon/blob/main/15654_N_and_M.cpp) · [15663](https://github.com/8t-truck/baek_joon/blob/main/15663_N_and_M_9.cpp) · [15666](https://github.com/8t-truck/baek_joon/blob/main/15666_N_and_M_12.cpp) · [16943](https://github.com/8t-truck/baek_joon/blob/main/16943_rearrange_nums.cpp) · [18429](https://github.com/8t-truck/baek_joon/blob/main/18429_loss_weight.cpp)

**누적 합·투 포인터·이분 탐색**

[1920](https://github.com/8t-truck/baek_joon/blob/main/1920_find_num.cpp) · [1940](https://github.com/8t-truck/baek_joon/blob/main/1940_joo_mong%28two_pointer%29.cpp) · [2015](https://github.com/8t-truck/baek_joon/blob/main/2015_sum_of_nums.cpp) · [2018](https://github.com/8t-truck/baek_joon/blob/main/2018_sum_of_nums_5.cpp) · [2230](https://github.com/8t-truck/baek_joon/blob/main/2230_sort_num.cpp) · [2343](https://github.com/8t-truck/baek_joon/blob/main/2343_guitar_lesson.cpp) · [2805](https://github.com/8t-truck/baek_joon/blob/main/2805_cut_tree.cpp) · [5549](https://github.com/8t-truck/baek_joon/blob/main/5549_planet_exploration.cpp) · [10986](https://github.com/8t-truck/baek_joon/blob/main/10986_remain_sum.cpp) · [11659](https://github.com/8t-truck/baek_joon/blob/main/11659_sum_of_sector.cpp) · [11660](https://github.com/8t-truck/baek_joon/blob/main/11660_sum_of_sector.cpp) · [15724](https://github.com/8t-truck/baek_joon/blob/main/15724_count_lands.cpp)

**자료구조**

[1715](https://github.com/8t-truck/baek_joon/blob/main/1715_arrange_cards.cpp) · [1764](https://github.com/8t-truck/baek_joon/blob/main/1764_replay.cpp) · [1874](https://github.com/8t-truck/baek_joon/blob/main/1874_stack_array.cpp) · [1927](https://github.com/8t-truck/baek_joon/blob/main/1927_min_heap.cpp) · [1991](https://github.com/8t-truck/baek_joon/blob/main/1991_travals.cpp) · [5430](https://github.com/8t-truck/baek_joon/blob/main/5430_AC.cpp) · [9375](https://github.com/8t-truck/baek_joon/blob/main/9375_fasion_queen.cpp) · [10816](https://github.com/8t-truck/baek_joon/blob/main/10816_number_card.cpp) · [10845](https://github.com/8t-truck/baek_joon/blob/main/10845_Queue.cpp) · [11866](https://github.com/8t-truck/baek_joon/blob/main/11866_josephus.cpp) · [17219](https://github.com/8t-truck/baek_joon/blob/main/17219_find_passwords.cpp)

**정렬**

[1181](https://github.com/8t-truck/baek_joon/blob/main/1181_word_array_2.cpp) · [2108](https://github.com/8t-truck/baek_joon/blob/main/2108_statistics.cpp) · [2751](https://github.com/8t-truck/baek_joon/blob/main/2751_array_number.cpp) · [10814](https://github.com/8t-truck/baek_joon/blob/main/10814_sort_age.cpp) · [10989](https://github.com/8t-truck/baek_joon/blob/main/10989_sort_nums.cpp) · [11650](https://github.com/8t-truck/baek_joon/blob/main/11650_sort_x_y.cpp)

**수학·문자열·구현**

[1074](https://github.com/8t-truck/baek_joon/blob/main/1074_Z.cpp) · [1094](https://github.com/8t-truck/baek_joon/blob/main/1094_stick.cpp) · [1138](https://github.com/8t-truck/baek_joon/blob/main/1138_line_by_one.cpp) · [1252](https://github.com/8t-truck/baek_joon/blob/main/1252_binary_plus.cpp) · [1456](https://github.com/8t-truck/baek_joon/blob/main/1456_almost_primary.cpp) · [1546](https://github.com/8t-truck/baek_joon/blob/main/1546_average.cpp) · [1676](https://github.com/8t-truck/baek_joon/blob/main/1676_factorial_count_zero.cpp) · [2609](https://github.com/8t-truck/baek_joon/blob/main/2609_common_divisor_multiple.cpp) · [2869](https://github.com/8t-truck/baek_joon/blob/main/2869_snail.cpp) · [11047](https://github.com/8t-truck/baek_joon/blob/main/11047_coin_0.cpp) · [11050](https://github.com/8t-truck/baek_joon/blob/main/11050_Binomial_Theorem.cpp) · [13276](https://github.com/8t-truck/baek_joon/blob/main/13276_Prefix_Suffix.cpp) · [17609](https://github.com/8t-truck/baek_joon/blob/main/17609_palindrome_in_chinese.cpp) · [28702](https://github.com/8t-truck/baek_joon/blob/main/28702_Fizz_Buzz.cpp)

## 프로그래머스

[개인정보 수집 유효기간](https://github.com/8t-truck/programmers/blob/main/150370) · [신고 결과 받기](https://github.com/8t-truck/programmers/blob/main/92334) · [점프와 순간 이동](https://github.com/8t-truck/programmers/blob/main/12980_jump_and_%20teleportation) · [선인장 숨기기](https://github.com/8t-truck/programmers/blob/main/%EC%84%A0%EC%9D%B8%EC%9E%A5%EC%88%A8%EA%B8%B0%EA%B8%B0) · [순서대로 방문하기](https://github.com/8t-truck/programmers/blob/main/%EC%88%9C%EC%84%9C%EB%8C%80%EB%A1%9C%EB%B0%A9%EB%AC%B8%ED%95%98%EA%B8%B0) · [아기 고래의 항해](https://github.com/8t-truck/programmers/blob/main/%EC%95%84%EA%B8%B0%EA%B3%A0%EB%9E%98%EC%9D%98%ED%95%AD%ED%95%B4)
