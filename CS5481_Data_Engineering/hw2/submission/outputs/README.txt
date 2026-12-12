CS5481 Data Engineering - Assignment 2 - Output Files
Name: YU XXXX    Student ID: XXXX

The main submission is CS5481_HW2_XXXX_YuXXXX.ipynb
(written answers + code + executed outputs).

This folder contains the output files requested by the assignment
("Include the required output files"), grouped by question.
Every figure also appears inline in the notebook; these are the original files.

== Q1 (a) 20 synthetic rating records + distribution plot ==
  q1a_records.csv            20 records (user_id, movie_id, rating, timestamp)
  rating_distribution.png    bar chart of the rating distribution

== Q1 (b) dirty data and cleaned result ==
  q1b_dirty_users.csv        22 rows (the four dirtying rules applied)
  q1b_clean_users.csv        20 cleaned rows (with gender/occupation one-hot)

== Q1 (c) integrated table and Surprise triplets ==
  q1c_integrated.csv         table (i): 3,049 rows x 23 columns
  q1c_triplets.csv           table (ii): 3,049 rows x 3 columns

== Q2 B+ tree figures (p = 3) ==
  q2_b_after_51.png          (b) step 3: 1 level -> 2 levels
  q2_b_after_63.png          (b) step 5: 2 levels -> 3 levels
  q2_b_after_96.png          (b) step 9: 3 levels -> 4 levels (final tree)
  q2_c_42.png                (c) after inserting 42
  q2_c_94.png                (c) after inserting 94
  q2_c_29.png                (c) after inserting 29
  q2_d_step1.png             (d) after deleting 31
  q2_d_step2.png             (d) after deleting 44
  q2_d_step3.png             (d) after deleting 51
  q2_d_step4.png             (d) after deleting 61
  q2_d_step5.png             (d) after deleting 63 (exactly two levels)

== Q4 (c) recommender results ==
  q4c_results.json           metrics, included/excluded users, example top-10 and R_u
