
```bash
python -m visuals.pygame_game # user
python -m visuals.pygame_game --ai # ai
```

bellman.py :

\[
V(s)=1+\frac{1}{6}\sum_{d=1}^{6}
\begin{cases}
V(s), & A(s,d)=\varnothing\\
\min\limits_{a\in A(s,d)}
V(T(s,a,d)), & \text{otherwise}
\end{cases}
\]
