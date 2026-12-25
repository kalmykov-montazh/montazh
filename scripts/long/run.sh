(python3 film.py film 0 1226 s1.mp4; python3 film.py film 2327 5500 s3.mp4; python3 film.py film 8696 11900 s5.mp4) > r1.txt 2>&1 &
(python3 film.py film 1226 2327 s2.mp4; python3 film.py film 5500 8696 s4.mp4; python3 film.py film 11900 15060 s6.mp4) > r2.txt 2>&1 &
wait; echo все > gotovo.txt
