"""GL(2) v1.1.1 finite certificates. Standard library only. No input files or network."""
from fractions import Fraction as F
from functools import lru_cache

from math import comb, factorial, gcd


def check(ok, label):
    if not ok:
        raise ArithmeticError(label)


def fixed(x, places=12):
    """Decimal rounded down, for display only."""
    n = x * 10**places // 1
    return f"{n // 10**places}.{n % 10**places:0{places}d}"


# Primal cosine coefficients and periodic dual data (see manuscript).
PRIMAL = (
    3125625446, 6221105433, 6142978306, 6026122284, 5876483353, 5699001562, 5498629093, 5283070251,
    5055800036, 4820183728, 4580710612, 4340211378, 4101960524, 3863146347, 3621921954, 3381391757,
    3142664673, 2906181526, 2671582758, 2438888075, 2209258339, 1983935984, 1761163094, 1541907452,
    1327334643, 1119074410, 918891332, 727838603, 549039169, 384694773, 236709345, 107336353,
    0, -75175544, -120066036, -142458498, -147070729, -138105691, -118474429, -94349739,
    -69175672, -44303917, -22571476, -6855663, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, -1709119, -7572457, -15938392, -26073697, -36621943, -47446009, -56671640,
    -63156432, -67208539, -68721527, -66306731, -58199722, -44434034, -30336754, -18168166,
    -8613764, -2672134, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, -156971, -206608, -64838, 0, 0,
    0, 0, 0, 0, -802112, -3400957, -6345255, -8405506,
    -9651196, -9495054, -7810013, -4108345, -1147510, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, -535256, -834537, -744087, -698332, -255219, -25948,
    0, 0, 0, 0, -316731, -189346, 0, 0,
    0, 0, 0, -735503, -1544798, -1402896, -566095, 0,
    0, 0, 0, 0, 0, 0, 0, 0,
    0, -387829, -430167, -466632, -625207, -734478, -933973, -881677,
    -708030, -535001, -289397, -202725, -10949, 0, 0, 0,
    0, 0, -98131, -130756, 0, 0, -141416, -263228,
    -89428, 0, 0, 0, 0, 0, 0, 0,
    0,
)
DUAL = (
    9477958952, 0, 0, 0, 87823068, 34629514, 8904980, 4208912,
    9118724629, 0, 0, 0, 0, 236692715, 42945712, 154105286,
    8411756853, 0, 0, 31325284, 0, 61559427, 0, 204390072,
    7478723984, 648825, 0, 73927480, 0, 95318296, 116217375, 366042434,
    6499672977, 0, 37060691, 79975348, 0, 41698800, 91901928, 523274662,
    5436834911, 0, 0, 11373080, 81046741, 0, 0, 616251045,
    4351765747, 0, 0, 212892830, 68132070, 0, 47495576, 715248128,
    3372100113, 76053881, 0, 123397396, 108161361, 0, 3403624, 796962361,
    2347810112, 199328917, 0, 55146468, 140145790, 0, 0, 836547369,
    1705952452, 189208528, 88634327, 59817061, 84488259, 71644615, 125796047, 846850938,
    1042139429, 243213129, 194878409, 8088447, 97186989, 0, 234735479, 734078995,
    473156347, 276670664, 328525721, 0, 126300711, 104458321, 373041227, 740933187,
    194258657, 196416405, 451582504, 0, 116812465, 117371947, 510900097, 736875034,
    0, 151149351, 571477047, 22337432, 18626413, 17753798, 653542872, 694695693,
    0, 108304104, 671376926, 56366072, 71165390, 108233584, 841707402, 614581776,
    9595906, 61640192, 711111407, 51514485, 166437954, 4664958, 812114038, 608043096,
    194252504, 0, 803130115, 63832791, 137333445, 37091966, 903503745, 463365488,
    281162035, 34291496, 856493853, 152399846, 211438019, 53754398, 892779722, 300592011,
    394842823, 144741985, 835806064, 65685925, 240329726, 58087274, 868240392, 255608308,
    209147677, 0, 0, 0, 0, 4869316530, 4513464364, 13488107877,
    921536721, 0, 0, 0, 0, 264800186, 9146122396, 19162717576,
    1062906399, 0, 118230862, 0, 0, 815851946, 11893849600, 32693712417,
    0, 0, 1468228053, 0, 0, 0, 8120470023, 46199744134,
    0, 0, 0, 3307384295, 0, 0, 6927915640, 59085260958,
    0, 2127745842, 0, 4792907648, 2124829862, 0, 4645887503, 73271212502,
    462162748, 3640312999, 1907325953, 0, 4855730022, 2132447252, 650270356, 82497003731,
    1689137102, 4921637900, 2100424495, 2589317892, 4764259975, 3925351341, 971746686, 88577394266,
    4421709607, 3849787913, 7513040487, 686859490, 5476845600, 6991151534, 0, 94403616171,
    1378794623, 4150823750, 12398966215, 0, 4687124531, 8690340949, 0, 96249093546,
    1097499893, 3671262420, 15699598780, 2217775511, 2559063420, 11569835995, 0, 100391148543,
    0, 1707701480, 21092855504, 2369520610, 1396446201, 10060693346, 1723405869, 96979886909,
    104370993, 280885090, 24291239710, 5627698506, 0, 8692998682, 5542749078, 89866230670,
    1197494562, 0, 26230300075, 6932570818, 2084988160, 10379054605, 5540990600, 84368972656,
    0, 0, 28880213235, 7565960621, 1004448930, 9676802365, 6199869090, 74433741022,
    2216628368, 2346088558, 29416146987, 9448686202, 135444610, 9954841140, 12978185329, 61496558329,
    0, 8868995308, 28697481159, 8406193290, 2483327198, 9585031351, 14616907662, 51839861721,
    407939564, 14024434625, 27944764427, 7801064692, 358277808, 9936531202, 19769105794, 40407791522,
    121842666, 21519297055, 25454690911, 10449240564, 0, 9187578992, 24103423376, 29370047962,
    0, 21601850129,
)


THRESHOLD_DUAL = (
    92945183, 0, 0, 1371478, 3272950, 11960, 91964499, 0, 0, 0, 7850025, 2516596, 84641901,
    0, 0, 0, 10757862, 727275, 79372253, 2228876, 1233766, 0, 15705621, 3685174, 74095888,
    1349566, 255465, 0, 16373204, 1988071, 69488703, 3600603, 3620585, 0, 16715895, 4194404,
    67577169, 3142276, 4633740, 357749, 15683231, 2664913, 64678784, 2894994, 8867274, 0,
    11319642, 4993780, 32915562, 0, 0, 0, 39391631, 82437837, 9217401, 0, 0, 0, 33326702,
    77302585, 28189502, 9110015, 0, 0, 22595936, 139783241, 0, 0, 0, 0, 0, 100965399, 12578483,
    3258082, 48960585, 0, 0, 130956826, 0, 0, 25741018, 21594071, 0, 78651418, 0, 6957183,
    53018578, 25991816, 275100, 71525084, 19311621, 23869779, 29522083, 42493063, 30958866,
    19799799, 0, 200000000,
)


def primal():
    a, k = PRIMAL, 32
    n = len(a)-1
    mass = sum(a)
    check(n == 192 and mass > 0 and max(a[k:]) <= 0, "spectral tail")
    # Common n! scaling of the Bernstein expansion of T_j(2y-1).
    row = [0]*(n+1)
    for j, weight in enumerate(a):
        if weight:
            ext = [comb(n-j, i) for i in range(n-j+1)]
            for t in range(j+1):
                c = (-1)**(j-t)*comb(2*j, 2*t)*weight
                for i, mul in enumerate(ext):
                    row[i+t] += c*mul
    row = [v*factorial(i)*factorial(n-i) for i, v in enumerate(row)]
    check(row[-1] == factorial(n)*mass, "cosine normalization")
    stack = [(row, 0)]
    leaves = depth = 0
    while stack:
        v, d = stack.pop()
        if min(v) > 0:
            leaves += 1
            depth = max(depth, d)
            continue
        check(d < 28 and min(v[0], v[-1]) > 0, "Bernstein cover")
        left, right = [], []
        for shift in range(n, -1, -1):
            left.append(v[0] << shift)
            right.append(v[-1] << shift)
            v = [x+y for x, y in zip(v, v[1:])]
        stack.extend([(left, d+1), (right[::-1], d+1)])
    def cost_at(width):
        h = width/k
        return (a[0]/h + h*(F(a[0], 3) + sum(i*a[i] for i in range(1, k))
                              + (F(k, 2)-F(1, 6))*a[k]))/mass

    check((leaves, depth) == (81, 12), "half-window cover")
    cost = cost_at(F(1, 2))
    check(cost == F(10376189297063, 4800000576096), "half-window cost")
    check((3-cost)/2 > F(".4191470"), "GRH primal")
    print("GRH primal", leaves, depth, mass, cost, (3-cost)/2, fixed((3-cost)/2))
    return cost_at


def dual(data, a, k, n, unit, target, margin):
    # Machin identity. Integer intervals enclose each cosine on the exact grid.
    def arctan(q, n):
        return sum(F((-1)**i, (2*i+1)*q**(2*i+1)) for i in range(n+1))
    pi0 = 16*arctan(5, 23)-4*arctan(239, 6)
    pi1 = 16*arctan(5, 24)-4*arctan(239, 7)
    scale = 10**20
    p = F(pi0*scale//1, scale)
    check(3 < p <= pi0 < pi1 < p+F(1, scale) < 4, "pi enclosure")
    check(F(4**44, factorial(44)) < F(1, scale), "Taylor error")
    h = a/k
    check(0 < a <= 1 and (unit*h).denominator == 1, "exact mesh")
    c = F(data[-1], unit)
    check(len(data) == 2*(n-k)+2 and min(data) >= 0 and c == target,
          "dual signs and target")
    atoms = [unit] + [0]*(k-1) + list(data[:n-k+1])
    # In units of 1/unit. Endpoint n is shared between two periods.
    vals = [i*int(unit*h)-data[-1] for i in range(k+1)]
    vals += [b-data[-1] for b in data[n-k+1:-1]]
    check(len(vals) == len(atoms) == n+1, "periodic data")
    cosines = []
    for i in range(n+1):
        x = p*i/n
        v = sum((-1)**j*x**(2*j)/factorial(2*j) for j in range(22))
        cosines.append(v*scale//1)
    cosines += cosines[-2:0:-1]

    def linear_cosine(weights, i, last):
        w = [weights[0]] + [2*t for t in weights[1:-1]] + [last*weights[-1]]
        center = sum(v*cosines[i*j % (2*n)] for j, v in enumerate(w))
        err = 3*sum(map(abs, w))
        return F(center-err, unit*scale), F(center+err, unit*scale)

    gap = F(1)
    for i in range(n+1):
        lo, _ = linear_cosine(atoms, i, 2)
        v, _ = linear_cosine(vals, i, 1)
        upper = 1 if i == 0 else 2*(1-F(cosines[i]-3, scale))/(p*i/n)**2
        gap = min(gap, lo+min(0, v)*upper*h)
    check(gap > margin, "dual all Fourier coefficients")
    print("periodic dual", a, "cost >=", c, "margin >=", fixed(gap))
    return c


# Coefficients in powers x^1, x^2, ... in units 10^-8. A tuple of
# marks denotes an ORDERED sum over distinct prime divisors.
UNIT = 10**8
WIDE = {
    (): (204167940, -322608721, 373618589, -110372160, -221936586, 312009075, -178659380, 48721474, -4940231),
    (2,): (-1162971777, 3236170161, -3615244630, 1327916656, 638888071, -665603214, 149889072),
    (2, 2): (4510409743, -10859800173, 9022211766, -2502056371, -25291433),
    (2, 2, 2): (-6119948178, 8628861375, -2849494575),
    (2, 2, 2, 2): (1161260395,),
    (2, 2, 3): (42489264175, -31993740175),
    (2, 2, 4): (-43209325761,),
    (2, 3): (-38860256048, 75436752190, -44738544197, 7079823286),
    (2, 3, 3): (-50537356300,),
    (2, 4): (111171083636, -150912814546, 47700644902),
    (2, 5): (-204685220174, 146555040408),
    (2, 6): (184557945684,),
    (3,): (6218094060, -16745683580, 16317804058, -5139145417, -1244709987, 762690302),
    (3, 3): (65988250982, -90441583848, 28977948317),
    (3, 4): (-259180725468, 187994507068),
    (3, 5): (246014742859,),
    (4,): (-26300095032, 60840172243, -47256883624, 10709638268, 1041553341),
    (4, 4): (130500117819,),
    (5,): (87369923923, -160345915671, 86363026521, -10580942479),
    (6,): (-213365771832, 272132343351, -77323179473),
    (7,): (325246060348, -220739391356),
    (8,): (-209431477031,),
}
FULL = {
    (): (180902205, -216249552, 212062982, -93489324, 15889228, 884461),
    (2,): (-585326726, 1117258454, -906182752, 329627971, -46106520),
    (3,): (1955921405, -3451493090, 2121477428, -469014854),
    (4,): (-4658498810, 6075471503, -2224538680),
    (2, 2): (829424434, -1123089210, 409501466),
    (2, 3): (-3191760809, 2651557564),
    (5,): (6715415933, -5440801496),
    (2, 2, 2): (-183353245,),
    (2, 4): (2921177779,),
    (3, 3): (1688627315,),
    (6,): (-4498418825,),
}
TWO = {(): (130249504, -53531814, 20564726, 2839432, -121848),
       (2,): (-92593904, 14191290, -5081549)}
PRIME = {(): (123751848, -43374332, 18258028, 1677410, -312954),
         (2,): (-74327413, 12249653, -2627312)}
SQUARE = {(): (109753369, -19300315, 9515307, 245713, -214074),
          (2,): (-33626778, 4942445, -143273)}
AVERAGE = {(): (114343264, -27710641, 13142667, 526395, -301685),
           (2,): (-47588851, 7765529, -599687)}
SINGLE = [
    (85559951, -1654508, 16094557),
    (85190932, 546594, 12430144, 1832330),
    (85247598, -18602, 14124221, -143583, 790366),
    (85246163, 2890, 14023991, 56824, 610016, 60116),
]


@lru_cache(None)
def match(left, right):
    """Collect exponents of U+lambda*b0, V+lambda*a0 for partial matchings."""
    if not left:
        if not right:
            return {(0, 0): 1}
        return {(j, i): v for (i, j), v in match(right, ()).items()}
    a, rest = left[0], left[1:]
    result = {}

    def add(i, j, v):
        result[i, j] = result.get((i, j), 0) + v

    for (i, j), v in match(rest, right).items():
        add(i, j, v)
        add(i+a, j, -v)
    for pos, b in enumerate(right):
        weight = factorial(a+b-1)//(factorial(a-1)*factorial(b-1))
        for (i, j), v in match(rest, right[:pos]+right[pos+1:]).items():
            add(i, j, v*weight)
    return result


def binomial(i, m):
    if i <= 1:
        return int(m <= 1-i)
    return (-1)**m*comb(i+m-2, m)


ORDER = 66


@lru_cache(None)
def convolution(p, q, i, j):
    # Return unweighted and mixed-derivative numerators at each total degree.
    out = []
    for n in range(ORDER+1):
        h = w = 0
        for m in range(n+1):
            t = binomial(i, m)*binomial(j, n-m)
            t *= comb(p+q+i+j+n-2, p+i+m-1)
            h += t
            w += t*m*(n-m)
        out.append((h, w))
    return out


def quadratic(data):
    check(sum(data[()]) == UNIT, "leading coefficient")
    basis = [(a, p, x) for a, row in data.items() for p, x in enumerate(row, 1)]
    h, w = [F(0)]*(ORDER+1), [F(0)]*(ORDER+1)
    tail = 0
    buckets = {}
    for idx, (a, p, x) in enumerate(basis):
        for jdx, (b, q, y) in enumerate(basis[:idx+1]):
            size = p+q+sum(a)+sum(b)
            mul = x*y*factorial(p)*factorial(q)*(1 if idx == jdx else 2)
            for (i, j), coeff in match(a, b).items():
                value = coeff*mul
                tail += abs(value)*2**(size+i+j)
                key = (size, p, q, i, j)
                buckets[key] = buckets.get(key, 0)+value
    for (size, p, q, i, j), weight in buckets.items():
        if weight:
            for n, (a, b) in enumerate(convolution(p, q, i, j)):
                den = UNIT**2*factorial(size+n-1)
                h[n] += F(weight*a, den)
                w[n] += F(weight*b, den)
    return h, w, F(tail, UNIT**2)


def certificate(label, data, lam, r, b, target):
    lam, r, b, target = map(F, (lam, r, b, target))
    check(0 < 2*lam < 1 and 1 <= r <= 3 and lam*r <= 1 and 0 < b < 2,
          "strict interior and tail assumptions")
    h, w, tail = quadratic(data)
    er = sum(r**i/factorial(i) for i in range(ORDER+1))
    n0 = ORDER+1
    er_upper = er+2*r**n0/factorial(n0)
    result = 0
    for z, u, v, lower, upper in [(-r, 1, b, 1/er_upper, 1/er),
                                   (r, 1-b, -b, er, er_upper)]:
        total = 0
        for n, (a, t) in enumerate(zip(h, w)):
            deriv = a*(u*u+u*v*(n-1)/z) + v*v*(t+a*F(1-n, 2))/z**2
            total += (lam*z)**(n-1)*deriv/2
        result += total*(upper if total >= 0 else lower)
    error = 2*27*10*tail*(n0+1)**3*4**n0/factorial(n0)
    D = result+error
    check(0 < D < 1 and error < F(1, 10**15), "series control")
    bound = sum((1-D)**j/j for j in range(1, 41))/r
    check(bound > target, label)
    if list(data) == [()]:
        single_check(data[()], lam, r, b, D)
    print(label, "theta", 2*lam, "D <", fixed(D+F(1, 10**12)), "rate >", fixed(bound))
    return D


THETA_LO, THETA_HI = F(".32704812"), F(".32704814")
SEPARATION = (
    (".2535", ".1635", ".9998945", "2.44146", "1.093605", ".999459013045", ".00022164"),
    (".25374", ".16335", ".999986858", "2.466", "1.0938", ".999986594400", ".000005436"),
)


def moments():
    check(sum(map(len, WIDE.values())) == 67, "wide profile size")
    check(match((2,), (2,)) == {(0, 0): 7, (0, 2): -1, (2, 0): -1, (2, 2): 1},
          "shared prime factor")
    lam = F(".499999999")
    for poly, goal in zip(SINGLE, (".356267638", ".356268557", ".35626857390", ".35626857391")):
        certificate("degree "+str(len(poly)), {(): poly}, lam, "1.2419585", "1.0427636", goal)
    certificate("two", TWO, lam, "1.230976", "1.045845", ".36014175")
    certificate("full", FULL, lam, "1.231025", "1.045836", ".3601484424")
    certificate("wide", WIDE, ".49999999999999", "1.231025", "1.045836", ".36014844462")
    certificate("prime", PRIME, ".4", "1.439613", "1.063774", ".28211298")
    certificate("squarefree", SQUARE, ".1665", "2.44146", "1.093605", ".00538410")
    for omega, length, _, r, b, ceiling, rate in SEPARATION:
        lam = F(length)
        check(2*lam <= F(".327") < THETA_LO, "strict marked length separation")
        D = certificate("Square at "+omega, SQUARE, lam, r, b, rate)
        check(D < F(ceiling), "strict marked moment comparison")
    certificate("average", AVERAGE, ".249", "1.950645", "1.086126", ".12538798")


def single_check(row, lam, r, b, D):
    """Independently integrate the one-piece variational energy."""
    def norm(poly):
        return sum(x*y/F(i+j+1) for i, x in enumerate(poly) for j, y in enumerate(poly))

    def integral(u, v):
        return sum((2*r)**i/factorial(i)*(u*u/F(i+1)+2*u*v/F(i+2)+v*v/F(i+3))
                   for i in range(70))

    poly = [F(0)]+[F(x, UNIT) for x in row]
    er = sum(r**i/factorial(i) for i in range(70))
    a, z = integral(1, -b)/er, integral(r-b, -r*b)/er
    g = (1/er+er*(1-b)**2)/2
    energy = g+a*norm([i*x for i, x in enumerate(poly)][1:])/lam+lam*z*norm(poly)
    check(abs(energy-D) < F(1, 10**20), "independent single energy")


def single_cap():
    """Uniform exclusion for all 0 < lambda < 1/2, all r > 0 and real b."""
    cap = F(".3562685747")
    # Verify the cross-product series identity by polynomial interpolation.
    num = (135135, 62370, 3150, 28)
    den = (135135, 17325, 378, 1)
    for m in range(0, 16, 2):
        coeff = sum((den[i]*(m+1-2*i)-num[i])*factorial(m+1)//factorial(m+1-2*i)
                    for i in range(min(m//2, 3)+1))
        rhs = 1
        for i in range(7):
            rhs *= m-2*i
        check(coeff == rhs, "coth lower minorant")
    check(sum(F(8**i, factorial(i)) for i in range(20)) > 2000 and 1+10*cap > 3, "large r")
    f = factorial(48)
    exp = [f//factorial(i) for i in range(46)]
    check(sum(c*(-10)**i for i, c in enumerate(exp)) > 0, "E45 positive")
    # Sparse integral polynomials indexed by r and b.
    def add(*terms):
        z = {}
        for w, poly in terms:
            for ij, x in poly.items():
                z[ij] = z.get(ij, 0)+w*x
        return {ij: x for ij, x in z.items() if x}

    def mul(a, b):
        z = {}
        for (i, j), x in a.items():
            for (k, l), y in b.items():
                key = (i+k, j+l)
                z[key] = z.get(key, 0)+x*y
        return z

    def energy(p, q):
        return add(*[(1, mul(mul(x, y), {(i, 0): v//(i+j+1)
                                        for i, v in enumerate(exp) if (i+j) % 2 == 0}))
                     for j, x, y in [(0, p, p), (1, p, q), (1, q, p), (2, q, q)]])

    one, r, b = {(0, 0): 1}, {(1, 0): 1}, {(0, 1): 1}
    p, q = add((2, one), (-1, b)), add((-1, b))
    a = energy(p, q)
    z = energy(add((1, mul(r, p)), (-2, b)), mul(r, q))
    # a,z,g are 4*48! times A_-,B_-,G_-.
    end = add((1, one), (-1, b))
    g = add((2, {(i, 0): (-1)**i*c for i, c in enumerate(exp)}),
            (2, mul(mul(end, end), {(i, 0): c for i, c in enumerate(exp)})))
    s = cap.denominator**32
    upper = {(i, 0): (s*f//factorial(i))*(-cap.numerator)**i//cap.denominator**i
             for i in range(33)}
    terms = []
    for i in range(4):
        v = add((den[i]*s, g), (-4*den[i], upper), (2*num[i]*s, a))
        for j in range(3):
            v = mul(v, z if j < i else add((4, a)))
        terms.append((1, v))
    poly = add(*terms)
    nr, nb = map(max, zip(*poly))
    # r=10x, b=4y-1. Bernstein net in y then x, scaled by nr!*nb!.
    bnet = [[0]*(nb+1) for _ in range(nr+1)]
    for (i, j), c in poly.items():
        for t in range(j+1):
            bnet[i][t] += c*10**i*comb(j, t)*4**t*(-1)**(j-t)
    def net(row):
        n = len(row)-1
        return [sum(c*comb(n-i, j-i) for i, c in enumerate(row[:j+1]))*factorial(j)*factorial(n-j)
                for j in range(n+1)]
    grid = [net(row) for row in zip(*map(net, bnet))]

    def split(row):
        lo, hi = [], []
        for d in range(len(row)-1, -1, -1):
            lo.append(row[0] << d)
            hi.append(row[-1] << d)
            row = [x+y for x, y in zip(row, row[1:])]
        return lo, hi[::-1]

    stack = [(grid, 0)]
    leaves = depth = 0
    while stack:
        rows, level = stack.pop()
        if min(map(min, rows)) > 0:
            leaves += 1
            depth = max(depth, level)
            continue
        check(level < 60, "single cap subdivision")
        for half in zip(*map(split, rows)):
            stack.append((list(zip(*half)), level+1))
    check((leaves, depth) == (96, 36), "single cap cover")
    print("single cap", cap, "degrees", nr, nb, "cover", leaves, depth)


def level_checks():
    # A shorter admissible witness need not exclude all positive single lengths.
    first, second = (F(row[0]) for row in SEPARATION)
    check((F(".5")+first)*(1+THETA_HI) < 1, "first height still allows single")
    check((F(".5")+second)*(1+THETA_LO) > 1, "second height excludes single")
    for om, length, expected in [*(row[:3] for row in SEPARATION),
                                 (".0001", ".1665", ".6666333"),
                                 (".0005", ".249", ".749749"),
                                 (".05", ".4", ".99"),
                                 ("1e-10", ".499999999", ".9999999991999999998")]:
        omega, lam = F(om), F(length)
        rho = (F(1, 2)+lam)*(1+2*omega)
        delta = (1-rho)/40
        check(rho == F(expected) and 0 < omega < F(1, 2) and 0 < 2*lam < 1,
              "level conductor")
        check(delta > 0 and 2*rho-2+6*delta < 0, "long estimate")
        if lam == F(".1665"):
            check(3*rho < 2 and 2*lam > F(".32704814"), "short estimate")
        print("level omega", omega, "lambda", lam, "rho", rho)

    for p in (2, 3, 5, 11):
        for x in map(F, ("-2", "-1/2", "0", "3/4", "2")):
            e = (1+F(1, p))/((1+F(1, p))**2-x*x/p)
            check(e/p == 1/((p+1)*(1-p*x*x/(p+1)**2)), "old vector")
            check(x-x*p/(p+1) == x/(p+1), "old vector at p")

    cases = 0
    for c in range(2, 37):
        units = [(z, pow(z, -1, c)) for z in range(1, c) if gcd(z, c) == 1]
        for a in range(1, 18):
            for b in range(1, 18):
                g = gcd(a, b, c)
                fibers = {}
                for z, inv in units:
                    pair = (a*z % c, b*inv % c)
                    prod = pair[0]*pair[1]
                    check((prod-a*b) % c == 0 and prod % (g*g) == 0, "Poisson product")
                    fibers[pair] = fibers.get(pair, 0)+1
                check(max(fibers.values()) <= g, "Poisson fiber")
                cases += 1
    print("modular counting cases", cases)

# Coefficients of sum a_j T_j(x), obtained by LP then rounded and lifted.
A = (
    625121414, 1229123037, 1175640329, 1099434062, 1011184147, 916864648, 821097131,
    724961075, 628698986, 534052542, 441576672, 351785193, 265245478, 183910954,
    109753090, 47189747, 0, -24748087, -30161155, -23716700, -13270259,
    -4408358, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, -1046787, -4530208,
    -9087747, -12946481, -14180600, -12212545, -6563284, -1987971, 0,
    0, 0, 0, 0, 0, 0, 0,
    0, -122210, 0, 0, 0, -22164, -1061415,
    -1830227, -1560929, -362457, 0, 0, 0, 0,
    0, 0, -304367, -422675, -461644, -211094, 0,
    0, 0, 0, -43388, -233869, -141692,
)
K = 16


def certify_chebyshev(a):
    """Exact Bernstein convex-hull proof on [-1,1] with midpoint subdivision."""
    n = len(a) - 1
    # T_j(2t-1), degree-elevated in the unnormalised Bernstein basis.
    b = [0] * (n + 1)
    for j, aj in enumerate(a):
        if aj:
            for l in range(j + 1):
                value = aj * (-1)**(j-l) * comb(2*j, 2*l)
                for m in range(n-j+1):
                    b[l+m] += value * comb(n-j, m)
    b = [v * factorial(i) * factorial(n-i) for i, v in enumerate(b)]
    stack = [(b, 0)]
    leaves = 0
    depth = 0
    while stack:
        row, level = stack.pop()
        if min(row) > 0:
            leaves += 1
            depth = max(level, depth)
            continue
        check(level < 40 and row[0] > 0 and row[-1] > 0, "Bernstein certificate")
        stack.extend((child, level+1) for child in split_row(row))
    return leaves, depth


P0 = F(K*A[0], sum(A))
P1 = (F(A[0], 3) + sum(j*A[j] for j in range(1, K))
      + F(3*K-1, 6)*A[K]) / (K*sum(A))


def lp(d):
    return P0/d + P1*d


def lp_checks():
    check(sum(A) > 0 and max(A[K:]) <= 0, "Fourier sign outside the window")
    print("Bernstein leaves and depth:", certify_chebyshev(A))
    print("p, q:", P0, P1)
    half = lp(F(1, 2))
    check(half == F(1037672135959, 480000009216), "reported GRH constant")
    check(lp(F(11, 20)) == F(21078882424211, 10560000202752), "reported PC constant")
    print("LP(1/2), guarantee <=2:", half, (3-half)/2, fixed((3-half)/2))
    print("LP(11/20), guarantee simple:", lp(F(11, 20)), fixed(2-lp(F(11, 20))))
    check(half < F(216182, 100000), "strict improvement at 1/2")
    check(lp(F(54869835, 10**8)) > 2 > lp(F(54869836, 10**8)), "witness threshold")
    check(0 < P1 < P0, "decreasing witness on (0,1]")
    check(lp(F(11, 20)) < F("1.996106252"), "simple zeros at 0.55")
    # Independent exact integration of piecewise-linear Fourier data.
    for d in (F(1, 2), F(11, 20), F(1)):
        h = d/K
        y = [F(A[0], 1)] + [F(x, 2) for x in A[1:]]
        y = [v/(h*sum(A)) for v in y]
        check(h*(y[0]+2*sum(y[1:])) == 1, "F(0)")
        integral = sum(h*h*((3*j+1)*y[j]+(3*j+2)*y[j+1])/3 for j in range(K))
        check(y[0]+integral == lp(d), "exact triangular integrals")


# Polynomials keyed by powers of r and b. Common denominator 4*(order+3)!.
def plus(*terms):
    out = {}
    for multiplier, poly in terms:
        for key, v in poly.items():
            out[key] = out.get(key, 0) + multiplier*v
    return {k: v for k, v in out.items() if v}


def mul(p, q):
    out = {}
    for (i, j), a in p.items():
        for (l, m), b in q.items():
            k = (i+l, j+m)
            out[k] = out.get(k, 0) + a*b
    return out


def energy_polys(order=49):
    den = 4*factorial(order+3)
    a, v, g = {}, {}, {}
    for i in range(order+1):
        h = den//factorial(i)
        t0, t1, t2 = [h//(i+j+1) if (i+j)%2 == 0 else 0 for j in range(3)]
        a[i, 0], a[i, 1], a[i, 2] = t0, -(t0+t1), (t0+2*t1+t2)//4
        v[i+1, 1], v[i+1, 2], v[i, 2] = -2*t0, t0+t1, v.get((i, 2), 0)+t0
        g[i, 0], g[i, 1], g[i, 2] = h*(1+(-1)**i)//2, -h, h//2
    v = plus((1, v), (1, {(i+2, j): z for (i, j), z in a.items()}))
    return den, a, v, g


def barrier_poly(xi):
    den, a, v, g = energy_polys()
    m, n = xi.numerator, xi.denominator
    x, y = plus((n*n, a)), plus((m*m, v))
    xx, xy, yy = mul(x, x), mul(x, y), mul(y, y)
    num = plus((945, xx), (420, xy), (15, yy))
    div = plus((945, xx), (105, xy), (1, yy))
    shifted = plus((1, g), (-den, {(0, 0): 1}))
    return plus((m, mul(shifted, div)), (n, mul(a, num)))


def bernstein_matrix(poly):
    """r=10*x, b=4*y-1. Return positive common scaling of Bernstein matrix."""
    nr, nb = map(max, zip(*poly))
    rows = [[0]*(nb+1) for _ in range(nr+1)]
    for (i, j), value in poly.items():
        base = value*10**i
        for l in range(j+1):
            rows[i][l] += base*comb(j, l)*4**l*(-1)**(j-l)
    def convert(row):
        n = len(row)-1
        c = [v*factorial(j)*factorial(n-j) for j, v in enumerate(row)]
        return [sum(comb(i, j)*c[j] for j in range(i+1)) for i in range(n+1)]
    return list(zip(*(convert(row) for row in zip(*map(convert, rows)))))


def split_row(row):
    """Integer de Casteljau subdivision, scaling each half by 2^degree."""
    left, right = [], []
    for k in range(len(row)-1, -1, -1):
        left.append(row[0] << k)
        right.append(row[-1] << k)
        row = [x+y for x, y in zip(row, row[1:])]
    return left, right[::-1]


def prove_rectangle(poly):
    matrix = bernstein_matrix(poly)
    stack = [(matrix, 0)]
    leaves, depth = 0, 0
    while stack:
        mat, k = stack.pop()
        if min(map(min, mat)) > 0:
            leaves += 1
            depth = max(depth, k)
            continue
        check(k < 68 and mat[0][0] > 0, "2D Bernstein proof")
        # Bisect b more often initially since the interval has width 4.
        if k < 4 or k % 2:
            kids = zip(*(split_row(row) for row in mat))
        else:
            kids = (list(zip(*child)) for child in zip(*(split_row(row) for row in zip(*mat))))
        stack.extend((child, k+1) for child in kids)
    return leaves, depth


def poly_value(poly, r, b):
    return sum(v*r**i*b**j for (i, j), v in poly.items())


def energy_upper(r, b):
    """Taylor integral upper bounds; e^10<3^10, |2v-1|<=1."""
    den, a, v, g = energy_polys(69)
    err = F(3**10 * 10**70, factorial(70))
    q = 1+abs(b)
    return (poly_value(a, r, b)/den + err*q*q,
            poly_value(v, r, b)/den + err*(r*q+abs(b))**2,
            poly_value(g, r, b)/den + err*(1+(1-b)**2)/2)


def cost_upper(theta, r, b):
    a, v, g = energy_upper(r, b)
    xi = theta/2
    z = xi**2*v/a
    check(0 < z < 2, "cosh tail range")
    top = sum(z**i/factorial(2*i) for i in range(16))
    bottom = sum(z**i/factorial(2*i+1) for i in range(16))
    return g + a/xi*(top+2*z**16/factorial(32))/bottom


def barrier_checks():
    lower, upper = THETA_LO, THETA_HI
    check(sum(F(8**i, factorial(i)) for i in range(18)) > 2000, "r >= 10")
    check(sum(F((-10)**i, factorial(i)) for i in range(50)) > 0, "Taylor positivity")
    # Degree-five polynomial identity for the continued fraction lower bound.
    for m in range(6):
        lhs = (945*m+(m+1)*m*(105*(m-1)-420)
               +(m+1)*m*(m-1)*(m-2)*(m-3-15))
        check(lhs == m*(m-2)*(m-4)*(m-6)*(m-8), "coth coefficient")
    certificate = prove_rectangle(barrier_poly(lower/2))
    check(certificate == (44, 26), "threshold cover")
    print("Mollifier rectangle leaves and depth:", certificate)
    r, b = F(246408, 100000), F(109368, 100000)
    upper_cost = cost_upper(upper, r, b)
    print("Threshold bracket:", lower, upper, "upper C/e^r:", fixed(upper_cost))
    check(upper_cost < F(".999999981"), "mollifier upper witness")


def cb_bounds(d):
    """Rational enclosures via cos(z) and sin(z)/z, z^2=d^2/2."""
    z2 = d*d/2
    def partial(offset, n):
        return sum((-z2)**j/factorial(2*j+offset) for j in range(n+1))
    low = d/2 + partial(0, 13)/(d*partial(1, 12))
    high = d/2 + partial(0, 12)/(d*partial(1, 13))
    return low, high


def kernel_checks():
    lo, hi = F(5501939647, 10**10), F(5501939648, 10**10)
    cost_at = primal()
    half = dual(DUAL, F(".5"), 8, 160, 10**10, F("2.1601850129"), F("9e-6"))
    check((3-half)/2 == F(".41990749355"), "half-window ceiling")
    a = F(".537")
    t = 2*a
    check(2/t+(t-1/t)*(2-a)/(1-a*a) < half, "rescaled half-window dual")
    lower, upper = F(".5475"), F(".54865702")
    dual(THRESHOLD_DUAL, lower, 6, 54, 10**8, 2, F("9e-7"))
    check(cost_at(upper) < 2 < cost_at(F(".54865701")), "rescaled primal")
    check(a < lower < upper < F(".54869836") < lo < hi, "strict Fourier separation")
    print("Delta_A in", lower, upper, "Delta_B in", lo, hi)
    check(cb_bounds(lo)[0] > 2 > cb_bounds(hi)[1], "exact bandwidth bracket")

if __name__ == "__main__":
    moments()
    single_cap()
    level_checks()
    barrier_checks()
    lp_checks()
    kernel_checks()
    print("PASS: all finite certificates, 0 failures")
