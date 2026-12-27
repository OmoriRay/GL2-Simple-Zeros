"""GL(2) v2.0.0 finite certificates. No external data needed for the arithmetic."""
from argparse import ArgumentParser
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations, permutations
from math import comb, factorial, gcd, lcm, prod
from pathlib import Path
import re


def check(ok, label):
    if not ok:
        raise ArithmeticError(label)


def fixed(x, places=12):
    """Decimal rounded down, for display only."""
    n = x * 10**places // 1
    return f"{n // 10**places}.{n % 10**places:0{places}d}"


# Primal cosine coefficients and periodic dual data (see manuscript).
PRIMAL = (
    25006149137, 49854652007, 49439409511, 48808250077, 47994665585, 47023049653, 45909005827,
    44673504576, 43340582340, 41940702828, 40479020819, 38970959697, 37440442652, 35904752742,
    34369583487, 32837653003, 31305507259, 29756704813, 28207986099, 26666772149, 25136188313,
    23616368937, 22108713144, 20610000183, 19117653426, 17647281641, 16198664719, 14767929821,
    13355123708, 11962204985, 10590229457, 9252199507, 7957724033, 6705565890, 5508445478,
    4376355716, 3318752703, 2342048620, 1454908534, 668485420, 0, -502085265, -843194453,
    -1048756025, -1151325558, -1174151563, -1129852632, -1028460561, -889309136, -733149076,
    -571543343, -410227225, -257484928, -132560761, -48388567, -5930790, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -6769741, -32655908, -80196592,
    -140412627, -205188349, -268268622, -334698296, -395544778, -449498166, -490660943,
    -517635556, -534021223, -535088403, -509861413, -452198840, -368420029, -275842972,
    -188637519, -113478229, -56798862, -19037143, -405835, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    0, 0, 0, 0, 0, 0, 0, 0, -551498, -564139, 0, -1343034, 0, 0, 0, 0, -230649, 0, 0, -1820511,
    -11387847, -26099936, -45345686, -63146226, -77552292, -85290503, -83180066, -72866862,
    -48571301, -24884571, -7679212, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -990978,
    -3762110, -6268275, -6672705, -4814271, -2241956, -97221, 0, 0, 0, 0, 0, 0, 0, -656886,
    -1922128, -2155408, -2295556, -1517426, 0, 0, 0, -3449944, -9310900, -12670269, -11601892,
    -4980356, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, -3030561, -4123712, -5102587, -7252518,
    -9248700, -10929797, -9332290, -6794172, -2369243, 0, 0, 0, 0, 0, 0, 0, -18736, 0, 0, 0,
    -155085, -741196, 0, 0, 0, -1493408, -3065509, -1824477, -765074, -20401, 0, 0, 0, 0, 0, 0,
    0, 0, 0, -1500874, -463741, 0, 0, 0, 0, 0, -871184, -1733290, -4031109, -5153861, -4582125,
    -3547678, -3146702, -2417749, -1579319, -845559, -190995, 0, 0, 0, 0, -10932, -191632,
)
DUAL = (
    28578203053, 0, 0, 0, 0, 12600883, 0, 176399323, 201200916, 436959845, 75814986, 55769301,
    27005611208, 0, 0, 0, 0, 0, 0, 67139745, 47292127, 569168276, 431905847, 0, 24094160345, 0,
    86691965, 0, 32153075, 63325071, 0, 0, 593535740, 674025802, 810895300, 81743206,
    20744669099, 0, 61924246, 0, 234530880, 0, 20575119, 26504440, 149614084, 1028975178,
    1127289325, 585379149, 17183792580, 0, 0, 30129600, 114554336, 179247704, 0, 0, 102288562,
    986459635, 1532716432, 1221700141, 13623796526, 122707816, 53085443, 0, 363178473,
    194194107, 276590825, 0, 0, 1007092402, 1619502777, 1832961006, 10112731757, 51884939,
    75974494, 0, 537211865, 2603626, 777851879, 80163589, 0, 892808725, 1904693683, 2931957198,
    7420159643, 79610744, 103181556, 0, 432030028, 122908721, 853049097, 302882830, 0,
    520580488, 1931821272, 4017608059, 4636632517, 208229387, 205589210, 301910942, 266950486,
    0, 1458714803, 730563972, 73680100, 393102226, 2162688202, 5110452836, 2954781422,
    188564534, 299583561, 181050154, 85949110, 18998218, 1300268900, 819047353, 23214170,
    90633352, 2589978176, 6406245484, 1605497566, 94434896, 699939960, 308987504, 0, 41707183,
    1371940978, 1161579126, 172647903, 0, 2834675884, 7180848061, 769766274, 133908673,
    621797317, 466560371, 0, 0, 1077929238, 1405722899, 0, 1137879, 3118678785, 8155184376,
    159924502, 0, 1061363889, 725537104, 71863227, 102887079, 756439122, 1487305356, 121479732,
    0, 3467220143, 8297443733, 0, 0, 1101443858, 997083341, 222479463, 30405194, 600444396,
    1669229813, 30932879, 2039632, 3661107860, 8050139309, 0, 0, 1413679507, 1321373714,
    376087322, 217997082, 385000667, 1647372504, 141021973, 221361634, 3779761432, 7623969315,
    152049958, 38083516, 1572320108, 1561190811, 330463832, 201405744, 94963904, 1727390454, 0,
    555661571, 3947061106, 6583463960, 400070660, 379073668, 1920616941, 1742872380, 376562507,
    289078961, 199454199, 1565430289, 65600189, 858458816, 3849880956, 5535396657, 595057419,
    804829938, 2401759695, 1701924007, 227597216, 385606682, 0, 1125927910, 80624152,
    1344120881, 3785396029, 4238982051, 763085980, 1850350130, 2878501502, 1717423760,
    209988937, 503345114, 22013653, 975710532, 66820638, 1562002359, 3270533227, 2933699020,
    385678000, 0, 0, 0, 0, 0, 7323197997, 3209742871, 18638613028, 2407830637, 17767807726,
    53036099437, 0, 0, 0, 0, 0, 0, 0, 0, 29928096786, 20878785074, 4501726548, 105356796727,
    3014830242, 0, 0, 217983490, 0, 0, 0, 0, 0, 47528641496, 0, 162555156297, 0, 0, 0,
    6159645361, 0, 0, 0, 0, 4597145481, 41377761045, 12842982173, 207214632786, 3238719362, 0,
    0, 0, 17958933951, 0, 0, 0, 0, 40441481980, 23573181369, 250885340168, 0, 1998315349, 0, 0,
    7392813536, 14786889891, 0, 0, 0, 23954803386, 43740664093, 292693187105, 5896091743, 0,
    2914831132, 4048883215, 0, 22781200437, 1546590764, 1455616787, 1232481904, 13689008937,
    46670720327, 311831628033, 1428787827, 6447609033, 0, 6077115263, 5623508188, 11983248724,
    21854438480, 27359015, 1778640356, 10518324277, 62603380654, 306532152971, 12012982611,
    5869169904, 8225252070, 0, 8696507369, 8629721944, 14578562594, 12063401985, 0, 0,
    68705728881, 293018537064, 4686724410, 4187337982, 17880843508, 12303027163, 13530818892, 0,
    17384431231, 30522335073, 8420669050, 3837287499, 63227753388, 254438888423, 2647618178,
    8385100642, 13611495801, 30603233055, 5933714273, 1661720464, 9010627222, 38604844795,
    11306988797, 4851923280, 71675448516, 210801866776, 0, 0, 24066469077, 54717742484, 0, 0,
    8231817654, 44860974586, 28211739340, 0, 81795479291, 149896483202, 4805721716, 1140796154,
    7869076311, 78018203669, 0, 1923504571, 1810960574, 49195326761, 34270887261, 5564149714,
    82571554105, 109548336633, 113177466, 1243890474, 7691236305, 89239272343, 1611119033,
    10702279859, 0, 40573521022, 45358734504, 8602577437, 84577143142, 80032606821, 0, 0, 0,
    92819093936, 11127019450, 9348079164, 3193468295, 35519677701, 50109582768, 7563512721,
    81289513097, 48669685604, 10099216379, 1796275941, 0, 81402447535, 28980881572, 18851170574,
    10340164296, 25082199447, 56860229579, 7111315943, 70585458245, 32997004333, 18865135300, 0,
    7634496971, 59318035857, 42553427725, 24222303598, 10155073766, 25158091814, 57655469113,
    4262820663, 60120006355, 19713584380, 30353468285, 4315518370, 10386423499, 43676562404,
    54868329709, 31408320268, 15073322345, 30841004363, 62291880290, 1748042978, 41462165418,
    9705545874, 42654088645, 0, 21166796707, 22391818330, 57551569602, 37914738951, 17974409344,
    27331925425, 63903419643, 8768160398, 36270029371, 1802251406, 48620838231, 64820467974,
)
THRESHOLD_DUAL = (
    28289833815, 0, 0, 0, 0, 23445405, 0, 191684408, 184575325, 537853417, 104181024, 74158974,
    26397425211, 0, 0, 0, 0, 0, 0, 77029950, 69074316, 722578339, 467732464, 0, 22956192810,
    3930138, 89729698, 0, 22007624, 76402309, 0, 0, 670397319, 1022256366, 770742009, 0,
    19037410089, 0, 71407959, 0, 254105722, 0, 16432178, 53480848, 194953685, 1676179116,
    980965574, 456231944, 14977766574, 0, 0, 0, 24503030, 219028573, 0, 0, 130284991,
    1870487889, 1175136056, 1024316332, 11012168653, 100876707, 46460817, 0, 412519665,
    183809068, 335656099, 0, 0, 2126886067, 1000969575, 1679482186, 7345439715, 1705015,
    8519551, 0, 552112507, 5351961, 697185208, 74139418, 0, 2118432858, 1061040884, 2851215097,
    4724055789, 0, 16508775, 0, 431792944, 95953130, 828783470, 283627124, 0, 1708643458,
    897153299, 3986729243, 2258048116, 130757398, 0, 221495470, 310797194, 0, 1360684366,
    813871260, 38550444, 1385707239, 902993898, 5122296932, 1105324400, 1958322, 173455885,
    37677007, 0, 0, 1389938897, 1265035497, 9652937, 753562883, 961134410, 6259016478,
    369750672, 0, 307283482, 229753518, 17340681, 69776108, 1596774413, 1932631256, 71175953,
    329740184, 947826391, 6780979072, 0, 0, 340218490, 287612402, 0, 0, 1648219702, 2581001289,
    95861375, 94482670, 847560116, 7226965893, 0, 1298158, 358334015, 515654869, 38335698,
    122035395, 1480850779, 3167433969, 447611151, 0, 1075516927, 6838852228, 0, 43138498,
    280778742, 928662281, 236632233, 87157796, 1259540541, 3702631647, 708009919, 0, 879742001,
    6301890098, 257800712, 0, 102987738, 1315337605, 407470048, 550254612, 946690845,
    4003415898, 996709784, 282147662, 953701724, 5339519299, 530521051, 0, 112978347,
    1610658331, 659303865, 839250016, 404362690, 4175524937, 1173946862, 571755233, 687285681,
    4236857272, 659099813, 66166533, 10282472, 1970612304, 1094112192, 1587650583, 264729242,
    3925337008, 1284579450, 1138904549, 515443138, 3174351014, 752217246, 56481949, 0,
    2025455953, 1379582642, 2066853028, 0, 3806439989, 1437633777, 1426028747, 222542340,
    2182468723, 662754254, 603097270, 0, 2055360991, 1552551678, 2739731630, 9635635,
    3237439537, 1592251968, 1915020449, 76973988, 1111265178, 299288976, 0, 0, 0, 0, 0,
    7667569195, 4092033178, 21519113894, 3530889009, 17582171177, 58755751091, 0, 0, 0, 0, 0, 0,
    0, 0, 31589940223, 25415648523, 2649247019, 115836591159, 3053169591, 0, 54589293,
    396114213, 0, 0, 0, 0, 0, 52117163085, 0, 178448309546, 0, 0, 0, 6258609921, 0, 0, 0, 0,
    3662915152, 42511115360, 16027333624, 227013424461, 2798004261, 0, 0, 0, 20535282752, 0, 0,
    0, 0, 38075318311, 33520400781, 271451071676, 0, 2568167778, 0, 0, 4570674424, 17692803396,
    258767199, 0, 0, 18877810562, 61802930557, 307080565241, 4868913761, 0, 4037885314,
    3227994058, 0, 21121190186, 10238686225, 1286102304, 982522799, 8310845751, 74023275017,
    315172895939, 0, 6888949246, 0, 4259006657, 6441094813, 11546781370, 28794853907,
    3500753853, 0, 7104286450, 100002392787, 295267740304, 8057285955, 4184954379, 10717996011,
    0, 7588597360, 7572601163, 26208275844, 14381184075, 0, 0, 119417299753, 263563053766, 0,
    3426777843, 13596887203, 15614901939, 14238160943, 0, 27116481196, 23145617052, 10587557421,
    7053023719, 134293672370, 207211598298, 0, 3109204434, 11440025207, 33013091244, 4812769323,
    0, 19640037507, 24197106190, 18226627995, 8956812721, 160963440513, 148692316177, 0, 0,
    9091177672, 61394157819, 0, 0, 10469774880, 24748662628, 34017729814, 0, 188994247095,
    87256167346, 0, 0, 0, 83131078971, 1337308170, 4289827258, 0, 18715300564, 40582861354,
    1225093998, 194093844504, 50598127621, 382168722, 0, 0, 91739758469, 0, 14006920272, 0,
    5738741517, 44033616729, 2653258207, 202766532802, 22370630057, 0, 0, 1730612998,
    97511495575, 7714759441, 7511835823, 1953206913, 682613684, 42346508146, 2653619124,
    192914374189, 6486637628, 4593116026, 6844007269, 0, 92457668004, 14391527323, 16542231118,
    3260693021, 0, 35998734594, 6186760758, 185325115280, 0, 7666385840, 11764523198,
    20287879623, 70446238839, 16958500951, 13537330191, 0, 6066046751, 35961603842, 0,
    162193459831, 7098510143, 9660870810, 20005514686, 39588128008, 58807307541, 13853884832,
    21726126065, 0, 2262693738, 33668562706, 12719108646, 131277319754, 8414581888, 23706684624,
    13668256032, 69708914892, 39951942902, 13880867943, 18361292661, 1190740715, 10030879815,
    20537160713, 24869418472, 100152949417, 15166831898, 27489773950, 60000000000,
)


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
HIGH = {
    (): (162026204, -142858626, 95826134, -685525, -20420938, 6112751),
    (2,): (-373458276, 476627974, -192710473, 6633312),
    (2, 2): (289301458, -150266867),
    (2, 3): (-514649062,),
    (3,): (976086289, -998368302, 194510479),
    (4,): (-1706954021, 802835857),
    (5,): (1334919983,),
}
MID = {
    (): (134622223, -75498112, 45942793, 766987, -7949251, 2115360),
    (2,): (-197276482, 219124977, -80184861, 2601888),
    (2, 2): (137967742, -71141002),
    (2, 3): (-264677967,),
    (3,): (463129096, -437906722, 85333868),
    (4,): (-738816687, 361857462),
    (5,): (558266929,),
}
DEEP = {
    (): (210804800, -360713372, 444404062, -101451931, -461561956, 730175581, -534643321, 211633153, -41265343, 2618327),
    (2,): (-1421365633, 4433713666, -5437453763, 1568949390, 2958626838, -3386418552, 1402822074, -209823442),
    (2, 2): (7448193073, -21059916313, 20551530936, -5314806589, -2825982527, 1345920339),
    (2, 2, 2): (-16542508975, 31590877318, -17400397606, 1974795434),
    (2, 2, 2, 2): (9152702823, -6289053963),
    (2, 2, 2, 3): (-43493421513,),
    (2, 2, 3): (171719035699, -224126105001, 62515855566),
    (2, 2, 4): (-345384570307, 224843022778),
    (2, 2, 5): (336962864465,),
    (2, 3): (-79365992237, 188831390556, -142658684958, 24812462035, 7171815046),
    (2, 3, 3): (-406019494631, 268197509754),
    (2, 3, 4): (831209141484,),
    (2, 4): (298872712315, -543840761896, 272887466824, -19867613946),
    (2, 5): (-818675516041, 991277362594, -234813292443),
    (2, 6): (1474788495420, -863581492438),
    (2, 7): (-1308305605862,),
    (3,): (8691572505, -26586369794, 28824439754, -6433058056, -10974515579, 8441172583, -1794454056),
    (3, 3): (178004312632, -328291369056, 169510410656, -14617708185),
    (3, 3, 3): (162254246756,),
    (3, 4): (-1040976870580, 1295623571355, -328540889720),
    (3, 5): (1962796524903, -1204800650070),
    (3, 6): (-1824961413983,),
    (4,): (-43188717349, 116227361835, -101942825980, 11869347210, 25402342575, -9332966606),
    (4, 4): (1042531485799, -649158339061),
    (4, 5): (-2009320382900,),
    (5,): (176550582405, -388303145972, 242918044384, 2532678261, -30614832931),
    (6,): (-568880472367, 921314672740, -328929159026, -41223048024),
    (7,): (1316466831531, -1321337539881, 133900587636),
    (8,): (-1855089697969, 739277784751),
    (9,): (1063385412537,),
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


def check_mark_pairs():
    """Independently enumerate shared labels and expand the unmatched factors."""
    def subsets(marks, shared):
        available = [v for i, v in enumerate(marks) if i not in shared]
        return [(sum(group), (-1)**n) for n in range(len(available)+1)
                for group in combinations(available, n)]

    for a in DEEP:
        for b in DEEP:
            terms = {}
            for n in range(min(len(a), len(b))+1):
                for left in combinations(range(len(a)), n):
                    for right in permutations(range(len(b)), n):
                        c = prod(a[i]*comb(a[i]+b[j]-1, b[j]-1) for i, j in zip(left, right))
                        for x, sign in subsets(a, left):
                            for y, other in subsets(b, right):
                                terms[x, y] = terms.get((x, y), 0)+sign*other*c
            check(terms == match(a, b), ("ordered mark pair", a, b))
    print("independent mark pairs", len(DEEP)**2)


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
    check(all(row and all(i >= 2 for i in a) for a, row in data.items()), "profile domain")
    basis = [(a, p, x) for a, row in data.items() for p, x in enumerate(row, 1)]
    h, w = [0]*(ORDER+1), [0]*(ORDER+1)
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
    # Clear factorial denominators once, including for the 97-term profile.
    common = factorial(max(key[0] for key in buckets)+ORDER-1)
    for (size, p, q, i, j), weight in buckets.items():
        if weight:
            for n, (a, b) in enumerate(convolution(p, q, i, j)):
                factor = weight*(common//factorial(size+n-1))
                h[n] += factor*a
                w[n] += factor*b
    return ([F(x, common*UNIT**2) for x in h],
            [F(x, common*UNIT**2) for x in w], F(tail, UNIT**2))


def certificate(label, data, lam, r, b, target, *, sums=None):
    lam, r, b, target = map(F, (lam, r, b, target))
    check(0 < 2*lam < 1 and 1 <= r <= 3 and lam*r <= 1 and 0 < b < 2,
          "strict interior and tail assumptions")
    h, w, tail = quadratic(data) if sums is None else sums
    er = sum(r**i/factorial(i) for i in range(ORDER+1))
    n0 = ORDER+1
    er_upper = er+2*r**n0/factorial(n0)
    result = lower_result = 0
    for z, u, v, lower, upper in [(-r, 1, b, 1/er_upper, 1/er),
                                   (r, 1-b, -b, er, er_upper)]:
        total = 0
        for n, (a, t) in enumerate(zip(h, w)):
            deriv = a*(u*u+u*v*(n-1)/z) + v*v*(t+a*F(1-n, 2))/z**2
            total += (lam*z)**(n-1)*deriv/2
        result += total*(upper if total >= 0 else lower)
        lower_result += total*(lower if total >= 0 else upper)
    error = 2*27*10*tail*(n0+1)**3*4**n0/factorial(n0)
    D = result+error
    check(0 < lower_result-error <= D < 1 and error < F(1, 10**15), "series control")
    bound = sum((1-D)**j/j for j in range(1, 41))/r
    check(bound > target, label)
    if list(data) == [()]:
        single_check(data[()], lam, r, b, D)
    print(label, "theta", 2*lam, "D <", fixed(D+F(1, 10**12)), "rate >", fixed(bound))
    return D


THETA_LO, THETA_HI = F(".32704812"), F(".32704814")
SEPARATION = (
    (".4068", ".1635", "1.2033236", "2.44146", "1.093605", ".999459013045", ".00022164"),
    (".40722", ".16335", "1.203608774", "2.466", "1.0938", ".999986594400", ".000005436"),
)

# Each level entry gives omega, lambda, rho, profile, r, b and rate.
LEVELS = (
    (".0001", ".1665", ".6666333", "Square", "2.44146", "1.093605", ".00538410"),
    (".0005", ".249", ".749749", "Average", "1.950645", "1.086126", ".12538798"),
    (".05", ".4", ".99", "Prime", "1.439613", "1.063774", ".28211298"),
    ("1e-10", ".499999999", ".9999999991999999998", "Full", "1.231025", "1.045836", ".3601484424"),
    (".05", ".4318181818", "1.02499999998", "High", "1.36566005", "1.05821669", ".3086669648"),
    (".2535", ".2476775", "1.1267499925", "Mid", "1.95765", "1.08629", ".1237222874"),
    (".25374", ".247519", "1.12686994212", "Mid", "1.95765", "1.08629", ".1235216369"),
    ("1e-10", ".49999999984", "1.000000000039999999968", "Deep", "1.231024955", "1.045836005", ".36014844451"),
)
WEIGHTS = ("Deep", ".499999999999999", "1.231024955", "1.045836005", ".3601484446236")
PROFILES = {"Square": SQUARE, "Average": AVERAGE, "Prime": PRIME, "Full": FULL,
            "Single": {(): SINGLE[-1]}, "Two": TWO, "High": HIGH, "Mid": MID, "Deep": DEEP}


def moments():
    check([sum(map(len, d.values())) for d in (HIGH, MID, DEEP)] == [19, 19, 97], "sizes")
    check(all(len(row)+sum(a) == 10 for a, row in DEEP.items()),
          "weighted degree ten")
    check(match((2,), (2,)) == {(0, 0): 7, (0, 2): -1, (2, 0): -1, (2, 2): 1},
          "shared prime factor")
    check(match((2, 2), (2, 2))[0, 0] == 1+4*6+2*6**2, "ordered repeated marks")
    check(match((2, 3), (3, 2))[0, 0] == 1+6+2*12+30+6*30+12**2, "mixed labels")
    lam = F(".499999999")
    for poly, goal in zip(SINGLE, (".356267638", ".356268557", ".35626857390", ".35626857391")):
        certificate("degree "+str(len(poly)), {(): poly}, lam, "1.2419585", "1.0427636", goal)
    certificate("two", TWO, lam, "1.230976", "1.045845", ".36014175")
    sums = {name: quadratic(data) for name, data in PROFILES.items() if name not in ("Single", "Two")}
    for omega, length, _, name, r, b, rate in LEVELS:
        certificate(name+" at "+omega, PROFILES[name], length, r, b, rate, sums=sums[name])
    name, length, r, b, rate = WEIGHTS
    certificate(name+" in weight", PROFILES[name], length, r, b, rate, sums=sums[name])
    for omega, length, _, r, b, ceiling, rate in SEPARATION:
        lam = F(length)
        check(2*lam <= F(".327") < THETA_LO, "strict marked length separation")
        D = certificate("Square at "+omega, SQUARE, lam, r, b, rate, sums=sums["Square"])
        check(D < F(ceiling), "strict marked moment comparison")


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
    check((F(".5")+first)*(1+THETA_HI) < 1+first/2, "first height still allows single")
    check((F(".5")+second)*(1+THETA_LO) > 1+second/2, "second height excludes single")
    check(first < (1-THETA_HI)/(1+2*THETA_HI)
          < (1-THETA_LO)/(1+2*THETA_LO) < F(".40684"), "single height interval")
    for om, length, expected, *_ in (*SEPARATION, *LEVELS):
        omega, lam = F(om), F(length)
        rho = (F(1, 2)+lam)*(1+2*omega)
        sigma = 1+omega/2-rho
        check(rho == F(expected) and 0 < omega < F(1, 2) and 0 < 2*lam < 1,
              "level conductor")
        check(sigma > 0 and (1+2*omega)*2*lam < 1-omega, "large divisors")
        losses = (rho+omega/2-F(3, 2), rho-1-omega, 2*rho-2-omega)
        check(losses == (omega-F(1, 2)-sigma, -omega/2-sigma, -2*sigma)
              and max(losses) < 0, "Ramanujan and both Poisson estimates")
        check(2*rho+F(3, 4)*(2*rho+2*omega)-12 < -6, "large moduli")
        if lam == F(".1665"):
            check(3*rho < 2 and 2*lam > F(".32704814"), "short estimate")
        print("level omega", omega, "lambda", lam, "rho", rho, "sigma", sigma)

    for p in (2, 3, 5, 11):
        for x in map(F, ("-2", "-1/2", "0", "3/4", "2")):
            e = (1+F(1, p))/((1+F(1, p))**2-x*x/p)
            check(e/p == 1/((p+1)*(1-p*x*x/(p+1)**2)), "old vector")
            check(x-x*p/(p+1) == x/(p+1), "old vector at p")

    cases = 0
    for c in range(2, 37):
        squarefree = [d for d in range(1, c+1) if c % d == 0
                      and all(d % (p*p) for p in range(2, d+1))]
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
                j = gcd(g, c//g)
                for d in squarefree:
                    check(lcm(d, g*j) % (d*j) == 0, "squarefree modulus grouping")
                    check(g*d == gcd(g, d)*lcm(d, g), "first modulus grouping")
                    if a % c == 0 or b % c == 0:
                        # One Kloosterman argument vanishes modulo c.
                        other = b if a % c == 0 else a
                        check(gcd(other, c)*d*d <= c*gcd(a, d)*gcd(b, d),
                              "exceptional modulus saving")
    print("modular counting cases", cases)

    # The Hessian determinant in log-scaled coordinates, including both signs.
    for t in (F(-7, 3), F(11, 2)):
        for q in (0, t, -t, 101*t):
            check((t-q)*(-t-q)-q*q == -t*t, "Bessel phase cancellation")

# One cosine array serves both window widths.
K = 40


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


def primal_checks():
    a, k = PRIMAL, K
    mass = sum(a)
    check(len(a) == 265 and mass > 0 and max(a[k:]) <= 0, "Fourier signs")
    cover = certify_chebyshev(a)
    check(cover == (245, 16), "cosine Bernstein cover")
    p = F(k*a[0], mass)
    q = (F(a[0], 3) + sum(j*a[j] for j in range(1, k))
         + F(3*k-1, 6)*a[k]) / (k*mass)
    check(0 < q < p, "decreasing witness on (0,1]")

    def cost(d):
        # Independently integrate each linear segment, including the endpoint.
        h = d/k
        y = [F(a[0])] + [F(x, 2) for x in a[1:]]
        y = [v/(h*mass) for v in y]
        check(h*(y[0]+2*sum(y[1:])) == 1, "F(0)")
        integral = sum(h*h*((3*j+1)*y[j]+(3*j+2)*y[j+1])/3 for j in range(k))
        check(y[0]+integral == p/d+q*d, "exact triangular integrals")
        return y[0]+integral

    half, extended = cost(F(".5")), cost(F(".55"))
    check(half == F(129701226355907, 60000000104220), "half-window cost")
    check(extended == F(13173228556055147, 6600000011464200), "extended cost")
    check((3-half)/2 == F(50298773956753, 120000000208440) > F(".4191564489"),
          "GRH multiplicity")
    check(2-extended == F(26771466873253, 6600000011464200) > F(".0040562828"),
          "simplicity with PC(.55)")
    print("cosine cover", cover, "GRH rate >", fixed((3-half)/2),
          "GRH + PC(.55) rate >", fixed(2-extended))
    return cost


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
    cost_at = primal_checks()
    half = dual(DUAL, F(".5"), 12, 240, 3*10**10, F("2.1606822658"), F("9e-7"))
    check((3-half)/2 == F(".4196588671"), "half-window ceiling")
    a = F(".537")
    t = 2*a
    check(2/t+(t-1/t)*(2-a)/(1-a*a) < half, "rescaled half-window dual")
    lower, upper = F(".5483"), F(".5486444616")
    dual(THRESHOLD_DUAL, lower, 12, 240, 3*10**10, 2, F("9e-7"))
    check(cost_at(upper) < 2 < cost_at(F(".5486444615")), "rescaled primal")
    check(a < lower < upper < F(".55") < lo < hi, "strict Fourier separation")
    print("Delta_A in", lower, upper, "Delta_B in", lo, hi)
    check(cb_bounds(lo)[0] > 2 > cb_bounds(hi)[1], "exact bandwidth bracket")


def check_tex():
    """Compare the published data with the exact objects used above."""
    tex = (Path(__file__).resolve().parents[1]/"paper"/"main.tex").read_text(encoding="ascii")

    def block(title):
        marker = r"\textbf{" + title + "}"
        check(tex.count(marker) == 1, title)
        body = tex.split(marker)[1].split(r"\begin{verbatim}", 1)[1]
        return body.split(r"\end{verbatim}", 1)[0].strip()

    for name, profile in PROFILES.items():
        rows = []
        for line in block(name).splitlines():
            fields = line.split()
            if not line[0].isspace():
                marks = fields.pop(0)
                rows.append((() if marks == "-" else tuple(map(int, marks.split(","))), []))
            rows[-1][1].extend(map(int, fields))
        check([(a, tuple(row)) for a, row in rows] == list(profile.items()), name)

    for name, array in [("Cosine", PRIMAL), ("Half-window periodic dual", DUAL),
                        ("Threshold periodic dual", THRESHOLD_DUAL)]:
        check(tuple(map(int, block(name+" array").split())) == array, name)

    for omega, length, _, name, r, b, rate in LEVELS:
        height = "$10^{-10}$" if omega == "1e-10" else omega
        check("&".join((name, height, length, r, b, rate))+r"\\" in tex, name+" row")
    name, *params = WEIGHTS
    check("&".join((name, "--", *params))+r"\\" in tex, "weight row")
    for omega, length, rho, r, b, ceiling, rate in SEPARATION:
        theta = fixed(2*F(length), len(length)-1)[1:].rstrip("0")
        check("&".join((theta, r, b, ceiling, omega, rho)) in tex and rate in tex,
              "separation row "+omega)
    results = tex.split(r"\begin{theorem}", 1)[1].split(r"\subsection", 1)[0]
    percentages = [F(x)/100 for x in re.findall(r"([\d.]+)\\%", results)]
    expected = [row[-1] for row in LEVELS if row[3] in ("High", "Mid")]
    expected += [SEPARATION[-1][-1], LEVELS[-1][-1], WEIGHTS[-1], ".35626857391",
                 ".3562685747", ".4191564489", ".4196588671", ".0040562828"]
    check(percentages == list(map(F, expected)), "theorem percentages and units")
    check(r".5483\le\Delta_A<.5486444616<.5501939647<\Delta_B<.5501939648" in results,
          "Fourier threshold statement")
    print("PASS printed profiles, Fourier arrays and moment parameters")


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--check-tex", action="store_true", help="also compare the printed witnesses")
    if parser.parse_args().check_tex:
        check_tex()
    check_mark_pairs()
    moments()
    single_cap()
    level_checks()
    barrier_checks()
    kernel_checks()
    print("PASS: all finite certificates, 0 failures")
