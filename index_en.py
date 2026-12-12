# Adds \index entries after bold terms and chapter/section titles of the English edition.
# Idempotent: places that already carry an \index entry are skipped.
import re, glob
BLOCK = {'Five Common Ideas','Learning from errors','Computing with uncertainty','Thinking backwards from the goal','Stability and step size','Model and reality',
 'Overview','Least squares and persistent excitation','Modelling','Problem statement','Algorithms','Inequalities','Distributions','Properties',
 'Design','Assumptions','The algorithm','The task','Basic structure','Compensation','Tracking','Prediction',
 'Fundamentals of Optimization','Numerical Foundations','Advanced Methods','Trust-Region Policy Optimization','Continuous Actions: DDPG, TD3 and SAC','Deep Q-Networks','The DQN algorithm','Further improvements','Which method for what?','Outlook','The Whole Way: a Search Drone','What holds the chain together','Signal','Model','Estimate','Decision','Action','Limits of plain policy gradient','Further directions',
 'Neural Networks in Brief','Structure and training','Overfitting and architectures','Metrics of object detection',
 'Fundamentals of Nonlinear Systems','What does nonlinear mean?','Typical nonlinear effects',
 'Existence and uniqueness of solutions','Existence and non-existence','Proof via polar coordinates',
 'Amplitude of weakly nonlinear systems','Notions of stability','Finding Lyapunov functions',
 'Switching surface in controllable canonical form','Sliding condition and reachability',
 'Review: Luenberger observer','Structure of the sliding mode observer','State Space and Least Squares',
 'Application: ego-motion from radar data','Statistics for Fusion','Prediction and update','Point estimators',
 'Parametric and non-parametric','Assumptions and the Gaussian product theorem','Scalar fusion of two measurements',
 'Problems of the EKF','EKF and UKF compared','Monte Carlo representation','Particle filter and Kalman filter',
 'Evaluating Estimators','Structure of a tracker','Distance measures','Assignment methods','Solution and stability',
 'Controllability and Observability','The control loop','Adaptive Systems and Random Processes','Mean squared error',
 'Signal model','Covariance matrix','Connections','One Equation, Many Faces: Riccati and the LQR',
 'The Riccati equation in four parts','Six ways to the LQR','Further Connections','Bellman everywhere',
 'Least squares in six disguises','Gradient descent and a common stability limit','Eigenvalues and eigenvectors',
 'Weighted samples','Switching: bang-bang, sliding mode and two-point control','Three ways to linearize',
 'Statistical tests','Optimization as a common language','A map','Discrete-time form','Design with Lyapunov',
 'Optimal step size','Models in regression form','Finding flat outputs','Problems of plain policy gradient',
 'Control with function approximation','Batch methods','Bias and variance','Incremental mean',
 'Sequential and simultaneous approach','The receding horizon principle','Optimality conditions',
 'Joint, marginal and conditional distributions','Transformation of several random variables',
 'Sum of independent random variables','Inequalities and Limit Theorems','Standard models',
 'Transformation of random variables','Univariate Random Variables','Multivariate Random Variables',
 'The probability model','Basic Structures of Adaptive Control','Trajectory planning and tracking control',
 'Duality of estimation and control','Derivative-free methods','Constrained Nonlinear Optimization',
 'Unconstrained Nonlinear Optimization','Standard form and geometry','The general optimization problem',
 'Gradient methods','Direct methods','Direct method','Equality constraints','Model-Free Prediction','Model-Free Control'}
MAP = {'GRPO: groups instead of a critic':'GRPO','Inequalities: the KKT conditions':'KKT conditions','Penalty and barrier methods':'penalty function',
 'Root finding with Newton\'s method':'Newton\'s method','Linear-quadratic regulator (LQR)':'LQR',
 'Pontryagin\'s minimum principle':'Pontryagin\'s minimum principle','Expectation and variance':'expectation',
 'Covariance and correlation':'covariance','Markov property and Markov chains':'Markov chain',
 'Return and discounting':'discounting','Policy and value functions':'value function',
 'Bellman Equations':'Bellman equation','Bellman equation for MRPs':'Bellman equation!for MRPs',
 'Bellman expectation equations':'Bellman equation!expectation','Bellman optimality equations':'Bellman equation!optimality',
 'Monte Carlo and temporal difference':'temporal-difference learning','$n$-step TD and TD($\\lambda$)':'TDlambda@TD($\\lambda$)',
 'SARSA and Q-learning':'Q-learning','The policy gradient theorem':'policy gradient theorem',
 'REINFORCE and baseline':'REINFORCE','Natural gradient and TRPO':'TRPO','DDPG and TD3':'DDPG',
 'Indirect method: stability to first order':'Lyapunov stability!indirect method','Lyapunov Stability':'Lyapunov stability',
 'Bayes for densities':'Bayes\' theorem','Covariance ellipses':'covariance ellipse','The $\\chi^2$ distribution':'chi2@$\\chi^2$ distribution',
 'The Bayes Filter':'Bayes filter','Discrete Bayes filter':'Bayes filter!discrete','The Linear Kalman Filter':'Kalman filter',
 'The stationary Kalman filter':'Kalman filter!stationary','SIS and degeneracy':'sequential importance sampling',
 'SIR and bootstrap filters':'SIR filter','NEES and ANEES':'NEES','The Cramér-Rao bound':'Cramer-Rao bound@Cramér-Rao bound',
 'Track management with the SPRT':'SPRT','State Space and Transfer Function':'state space','The state-space model':'state-space model',
 'Laplace transform and transfer function':'transfer function','z-transform and difference equation':'z-transform',
 'Stabilizability, detectability and the Kalman decomposition':'Kalman decomposition',
 'State Feedback and Observers':'state feedback','State feedback and pole placement':'pole placement',
 'Frequency Domain and Stability Margins':'frequency domain','Frequency response and Bode plot':'Bode plot',
 'The Nyquist criterion and stability margins':'Nyquist criterion','Random processes':'random process',
 'Gradient Methods and the LMS Algorithm':'LMS algorithm','Newton and gradient methods':'gradient method',
 'Principal axis transformation and KLT':'Karhunen-Loeve transform@Karhunen-Loève transform',
 'Eigenvector beamformer and power iteration':'eigenvector beamformer','Direction estimation with MUSIC':'MUSIC',
 'Self-tuning regulator (indirect)':'self-tuning regulator','Model reference adaptive system (direct)':'model reference adaptive system',
 'Recursive least squares with forgetting factor':'recursive least squares!with forgetting factor',
 'Self-Tuning Regulator with Pole Placement':'self-tuning regulator!with pole placement','The RST structure':'RST controller',
 'Relative degree and input-output linearization':'input-output linearization','Lie derivatives':'Lie derivative',
 'Flat systems':'flatness','Flatness-Based Control':'flatness-based control','Flatness-based control':'flatness-based control',
 'Covariance ellipse':'covariance ellipse','Sliding Mode Observers':'sliding mode observer','Limit Cycles':'limit cycle',
 'Direction field and isoclines':'isocline','Classification of singular points':'singular point',
 'Equilibria and linearization':'equilibrium','Moment generating function':'moment generating function',
 'Law of large numbers':'law of large numbers','Central limit theorem':'central limit theorem',
 'Iterative policy evaluation':'policy evaluation','Generalized policy iteration':'generalized policy iteration',
 'Markov Decision Processes':'Markov decision process','Function Approximation':'function approximation',
 'Optimal Control of Discrete-Time Systems':'optimal control!discrete-time','Optimal Control of Continuous-Time Systems':'optimal control!continuous-time',
 'Model Predictive Control':'model predictive control','Linear MPC':'MPC!linear','Nonlinear MPC':'MPC!nonlinear',
 'Sampling-based NMPC':'MPPI','Multi-Object Tracking':'multi-object tracking','Monte Carlo prediction':'Monte Carlo method',
 'Pareto optimality':'Pareto optimality','Multi-Objective Optimization':'multi-objective optimization',
 'Linear Optimization':'linear optimization','The simplex algorithm':'simplex algorithm','Line search':'line search',
 'Descent methods':'descent method','Numerical integration':'numerical integration','Nonlinear Optimization':'nonlinear optimization',
 'Convexity':'convexity','Dynamic programming':'dynamic programming','Dynamic Programming':'dynamic programming',
 'Algorithmic Differentiation':'algorithmic differentiation','Forward mode':'algorithmic differentiation!forward mode',
 'Reverse mode':'algorithmic differentiation!reverse mode','Probability':'probability','Conditional probability':'conditional probability',
 'Independence':'independence','Conditional expectation':'conditional expectation',
 'The multivariate normal distribution':'normal distribution!multivariate','Exploration':'exploration','Policy Gradient':'policy gradient',
 'Actor-critic':'actor-critic','Policy iteration':'policy iteration','Value iteration':'value iteration','Sliding Mode Control':'sliding mode control',
 'Equivalent control':'equivalent control','Chattering':'chattering','The Phase Plane':'phase plane',
 'Batch least squares':'least squares','Least squares':'least squares','Recursive least squares':'recursive least squares',
 'State-space models':'state-space model','The Extended Kalman Filter':'extended Kalman filter','The Unscented Kalman Filter':'unscented Kalman filter',
 'The unscented transformation':'unscented transform','The Particle Filter':'particle filter','Importance sampling':'importance sampling',
 'Resampling':'resampling','NIS':'NIS','Gating':'gating','Discrete-Time Systems':'discrete-time system','Exact discretization':'discretization',
 'The sampling theorem':'sampling theorem','Controllability':'controllability','Observability':'observability',
 'The Luenberger observer':'Luenberger observer','The separation principle':'separation principle','The Wiener Filter':'Wiener filter',
 'The Wiener-Hopf equation':'Wiener-Hopf equation','The LMS algorithm':'LMS algorithm','The NLMS algorithm':'NLMS algorithm',
 'Adaptive Interference Cancellation':'interference cancellation','System distance':'system distance','Array Signal Processing':'array signal processing',
 'Delay-and-sum beamformer':'delay-and-sum beamformer','MVDR beamformer':'MVDR beamformer','Gain scheduling':'gain scheduling',
 'Parameter Estimation':'parameter estimation','Model Reference Adaptive Control':'model reference adaptive control',
 'The MIT rule':'MIT rule','The Diophantine equation':'Diophantine equation','Exact Linearization':'exact linearization',
 'Zero dynamics':'zero dynamics','Input-state linearization':'input-state linearization','Scalarization':'scalarization',
 'The optimal control problem':'optimal control problem','The Hamilton-Jacobi-Bellman equation':'Hamilton-Jacobi-Bellman equation',
 'PPO':'PPO','Lyapunov Stability':'Lyapunov stability'}
ACR = re.compile(r'^[A-Z0-9]{2,}')
def entry(t, title=False):
    t = t.strip().rstrip(':').strip()
    if t in BLOCK or len(t) < 2: return None
    if t in MAP: t = MAP[t]
    elif title:
        t = re.sub(r'^(The|A|An) ', '', t)
        if ' and ' in t or ':' in t: return None
    if '@' in t: return t
    out=[]
    for p in t.split('!'):
        if not ACR.match(p) and p[:1].isupper() and p[1:2].islower() and not title: pass
        key = re.sub(r'[\\$\{\}^_]','',p).lower().replace('é','e').replace('è','e').replace('ö','o').replace('ü','u').replace('å','a')
        out.append(p if key==p else key+'@'+p)
    return '!'.join(out)
nb=ns=0
for f in ['en/linear.tex']+sorted(glob.glob('en/part*.tex')):
    lines=open(f).read().split('\n'); new=[]
    for L in lines:
        if '\\caption' in L or L.lstrip().startswith('%'):
            new.append(L); continue
        def bold(m):
            global nb
            e=entry(m.group(1))
            if not e: return m.group(0)
            nb+=1; return m.group(0)+'\\index{'+e+'}'
        L=re.sub(r'\\textbf\{([^{}$\\]+)\}(?!\\index)', bold, L)
        m=re.match(r'^\\(chapter|section)\{((?:[^{}]|\{[^{}]*\})+)\}((?:\\label\{[^}]*\})*)\s*$', L)
        if m and '\\index' not in L:
            e=entry(m.group(2), title=True)
            if e: L=L+'\\index{'+e+'}'; ns+=1
        new.append(L)
    open(f,'w').write('\n'.join(new))
print('bold',nb,'titles',ns)
