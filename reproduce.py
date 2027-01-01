"""从随附的计时数据与 DOM 记录复核《Web 界面测试中的异步等待综述》。"""
import csv
import hashlib
import json
import sys
from decimal import Decimal as D
from pathlib import Path
from statistics import mean

BASE = Path(__file__).resolve().parent

# 固定论文使用的表头与明细，防止两行数值互换后仍通过合计校验。
# 对解析后的单元格计算摘要，允许 BOM、引号和行尾格式不同。
CSV_DIGESTS = {
    'TRaf_计时明细.csv': '91d8d88b1a0e8ba4045fbda1a0a5ecf776282c4d88dd156a00879644b9a3e0f7',
    'WEFix_文件恢复数.csv': '55b2bbff52201642e2ae8db1147076dad90d7b0891ddedbcee76821ea793a957',
    'WEFix_套件耗时.csv': 'a11285297b1ba8657ce549c899ffd51c2f15fbea958f58b15cfa8d8ca27b6a50',
    '工业流程_配对耗时.csv': '74b4a6906c544a3f18a1ae432ff1d8dcc34ac627a7321422e3d8c9fea58571da',
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def read(name, count):
    with (BASE / 'data' / name).open(encoding='utf-8-sig', newline='') as handle:
        rows = list(csv.reader(handle))
    data = rows[1:]
    require(len(data) == count, f'{name} 记录数量应为 {count}，实际为 {len(data)}')
    cells = json.dumps(rows, ensure_ascii=False).encode('utf-8')
    require(hashlib.sha256(cells).hexdigest() == CSV_DIGESTS[name], f'{name} 表头或明细与原始记录不符')
    return data


def decrease(old, new):
    return (1 - sum(new) / sum(old)) * 100


def timings():
    print('§5.1　TRaf 公开数据，单位毫秒')
    rows = read('TRaf_计时明细.csv', 31)
    require([int(row[0]) for row in rows] == list(range(2, 33)), '工作表行号有误')
    differing = [int(r[0]) for r in rows if abs(D(r[5]) - D(r[7])) > D('.05')]
    require(differing == [14, 16], '原论文与复现包基线差异的行号改变了')
    for i in differing:
        row = rows[i-2]
        print(f'  K{i} {row[1]}  原稿 {row[7]}  复现包 {row[5]}')
    for key, size, expected in [('全部',31,('47.4','11.1')), ('T',13,('32.6','26.0')),
                                ('D',16,('48.8','1.3')), ('M',2,None)]:
        group = [r for r in rows if key == '全部' or r[2] == key]
        require(len(group) == size, f'{key} 组数量不符')
        w0, w1, t0, t1 = [[D(r[c]) for r in group] for c in (3,4,5,6)]
        a, b = decrease(w0,w1), decrease(t0,t1)
        if expected:
            require((f'{a:.1f}',f'{b:.1f}') == expected, f'{key} 组降幅不符')
        if key == '全部':
            values = [f'{mean(z):.2f}' for z in [w0,w1,t0,t1]]
            require(values == ['6528.06','3433.23','1675.32','1488.72'], '均值与论文不符')
        print(f'  {key} ({size})  等待参数 {mean(w0):.2f} → {mean(w1):.2f}，降 {a:.1f}%'
              f'  执行时间 {mean(t0):.2f} → {mean(t1):.2f}，降 {b:.1f}%')


def wefix():
    print('\n§6.1　WEFix 的恢复数')
    files = read('WEFix_文件恢复数.csv', 45)
    require([int(r[0]) for r in files] == list(range(1,46)), '原表 3 行次缺失或重复')
    totals = [sum(int(r[k]) for r in files) for k in range(2,7)]
    require(totals == [120,89,106,118,122], '恢复数不符')
    print('  自动、0.2 秒、0.5 秒、1 秒、2 秒', *totals)
    diffs = [int(r[2])-int(r[5]) for r in files]
    require([diffs.count(k) for k in [0,1,-1]] == [41,3,1], '逐行差值不符')
    print('  与固定 1 秒比较，41 行相等，3 行多 1 例，1 行少 1 例')
    for row, diff in zip(files,diffs):
        if diff:
            print(f'  原表第 {row[0]} 行 {row[1]}，差值 {diff:+d}')
    print('\n§6.2　表 3 的七个项目')
    suites = read('WEFix_套件耗时.csv', 7)
    require(len({r[0] for r in suites}) == 7, '项目重复')
    require([r[1] for r in suites if r[0]=='storybook'] == ['14'], '原表 4 基准值不符')
    for story in (14,16):
        base = [story if r[0]=='storybook' else int(r[1]) for r in suites]
        a,b = [[int(r[k]) for r in suites] for k in (2,3)]
        if story == 14:
            require([sum(base),sum(a),sum(b)] == [1326,1628,3474], '表 3 总耗时不符')
            print('  基准、WEFix、固定 2 秒的合计秒数',sum(base),sum(a),sum(b))
            for r in suites:
                if r[0] in ('redash','swiper'):
                    print(f'  {r[0]} 占基准时间 {int(r[1])/sum(base):.1%}，固定等待倍数 {int(r[3])/int(r[1]):.2f}')
        for key, data in [('WEFix',a), ('固定 2 秒',b)]:
            by_project = mean(t/s for t,s in zip(data,base))
            by_time = sum(data)/sum(base)
            print(f'  Storybook 基准 {story} 秒  {key}  项目等权 {by_project:.4f}  总时间比 {by_time:.4f}')
            expected = {(14,'WEFix'):(1.25,1.23), (14,'固定 2 秒'):(3.70,2.62),
                        (16,'WEFix'):(1.22,1.23), (16,'固定 2 秒'):(3.64,2.62)}
            require((round(by_project,2),round(by_time,2)) == expected[story,key], '耗时比不符')


def industrial():
    rows = read('工业流程_配对耗时.csv',5)
    require([int(r[0]) for r in rows] == [317421,317423,317425,317428,317429], '流程配对有误')
    x,y,z = [[D(t[k]) for t in rows] for k in (1,2,3)]
    require(all(a-b==c for a,b,c in zip(x,y,z)), '配对差不符')
    require([sum(x),sum(y),sum(z)] == [D('1236.37'),D('773.52'),D('462.85')], '表 4 合计不符')
    require(round(decrease(x,y),2)==D('37.44') and round(-decrease(y,x),2)==D('59.84'), '配对降幅不符')
    print('\n§6.3　表 4 的五条配对流程')
    print(f'  {sum(x)} 秒 → {sum(y)} 秒，节省 {sum(z)} 秒，下降 {decrease(x,y):.2f}%')
    print(f'  改以目标状态组为基准，固定等待组多用 {-decrease(y,x):.2f}%')


def trace_check(path):
    report = json.loads(path.read_text(encoding='utf-8'))
    require(report['sha256']==hashlib.sha256((BASE/'demo.html').read_bytes()).hexdigest(),
            '演示与记录版本不一致，请用 verify.cjs 重新生成记录')
    expected = {
        ('normal','甲乙'):('等待中','乙',2,True,True),
        ('normal','乙甲'):('乙','乙',1,True,True),
        ('bug','甲乙'):('甲','甲 → 乙',2,True,True),
        ('bug','乙甲'):('乙','乙 → 甲',1,True,False)
    }
    print('\n§7　表 5，依据每步的 DOM 读数和实际写入次序重新判定')
    print('  实现 顺序 首步数据 写入次序 首次所在步 首检 终点')
    cases = report['cases']
    require([(c['mode'],c['order']) for c in cases]==list(expected), '四格缺失或顺序有误')
    for c in cases:
        key = c['mode'],c['order']
        steps = c['samples']
        require(len(steps) == 3 and steps[0]['data'] == '等待中', f'{key} 初态或取样次数不符')
        for step in steps:
            require(step['selected'] == '乙', f'{key} 选中项不符')
            require(step['marker'] == ('旧值' if step['data'] == '甲' else ''), f'{key} 步末标记不符')
        for w in c['writes']:
            for phase in ('onDelivery', 'nextFrame'):
                snap = w[phase]
                require(snap['data'] == w['added'] and snap['selected'] == '乙',
                        f'{key} {phase} 读数与写入不符')
        require(c['writes'] and steps[-1]['data'] == c['writes'][-1]['added'], f'{key} 末次写入与终点不符')
        hits = [i for i in (1,2) if steps[i]['data']=='乙']
        require(bool(hits), f'{key} 未显示乙，无法首检')
        first = hits[0]
        def matches(s):
            return s['data']=='乙' and s['selected']=='乙'
        first_ok, end_ok = matches(steps[first]),matches(steps[-1])
        writes = ' → '.join(w['added'] for w in c['writes'])
        values = steps[1]['data'],writes,first,first_ok,end_ok
        require(values==expected[key], f'{key} 写入或核对结果不符 {values}')
        require(type(c['firstStep']) is int and c['firstStep'] == first and
                c['first'] is first_ok and c['end'] is end_ok and
                c['both'] is (first_ok and end_ok), f'{key} 与原记录的判定不符')
        first_label = '通过' if first_ok else '失败'
        labels = [[first_label if first == 1 else '待检查', '待检查'],
                  [first_label, '通过' if first_ok and end_ok else '失败']]
        require(c['labels'] == labels, f'{key} 页面判定与 DOM 读数不符')
        print(' ', *key, *values)
        if key==('bug','甲乙'):
            delivered = [v['onDelivery']['marker'] for v in c['writes']]
            end_of_step = [v['marker'] for v in steps[1:]]
            require(delivered==['','旧值'] and end_of_step==['旧值',''], '旧值标记时点不符')
            print('  标记取样：观察器收到写入时',delivered,'步骤完成时',end_of_step)


def lab_check(path):
    """用浏览器记录重算表 6。按最后发出的请求定义预期，不读取页面判定作为真值。"""
    from itertools import permutations
    report = json.loads(path.read_text(encoding='utf-8'))
    for name in ('lab.js', 'lab.html'):
        require(report['sha256'][name] == hashlib.sha256((BASE/name).read_bytes()).hexdigest(),
                f'{name} 与浏览器记录版本不符')
    queries = ('甲', '甲乙', '甲甲', '甲乙甲')
    trials = [(q, ''.join(seq)) for q in queries
              for seq in permutations('123'[:len(q)])]
    expected = {'all': (8,5,3,6), 'key': (11,7,4,4), 'id': (11,11,0,0)}
    rows = {(r['query'], r['order'], r['policy']): r for r in report['rows']}
    require(len(rows) == len(report['rows']) == 33, '回归记录重复或缺失')
    print('\n§7　表 6，11 个用例 × 3 种策略（同一次运行核对两个条件）')
    for policy in expected:
        name_hits = version_hits = missed = changed = pairs = 0
        for query, order in trials:
            r = rows.get((query, order, policy))
            require(r is not None, f'{query}/{order}/{policy} 缺少记录')
            target = f'{query[-1]}#{len(query)}'
            steps = r['steps']
            require(len(steps) == len(order) and steps[-1] == r['actual']
                    and target == r['target'], '期望值或终点与轨迹不符')
            # 每一步只能保留当前值或接收刚到的响应。
            for i, key in enumerate(order):
                value = query[int(key)-1] + '#' + key
                previous = steps[i-1] if i else '等待中'
                require(steps[i] in (previous, value), '写入了未到达的响应')
            ok = steps[-1] == target
            name = steps[-1].split('#')[0] == query[-1]
            require(r['nameOK'] is name and r['versionOK'] is ok, '页面判定与终点不符')
            name_hits += name
            version_hits += ok
            missed += name and not ok
            source = '123'[:len(query)]
            if order != source:
                pairs += 1
                changed += rows[query,source,policy]['actual'] != steps[-1]
        summary = dict(nameOK=name_hits, versionOK=version_hits, missed=missed,
                       pairs=pairs, changed=changed)
        require(summary == report['summary'][policy], '汇总和明细不符')
        require(pairs == 7 and (name_hits, version_hits, missed, changed) == expected[policy],
                f'{policy} 回归结果改变')
        print(f'  {policy}  名称通过 {name_hits}/11  版本通过 {version_hits}/11'
              f'  名称漏报 {missed}  变形关系被违反 {changed}/7')



if __name__ == '__main__':
    timings()
    wefix()
    industrial()
    trace_check(Path(sys.argv[1]) if len(sys.argv)>1 else BASE/'results'/'traces.json')
    lab_check(Path(sys.argv[2]) if len(sys.argv)>2 else BASE/'results'/'lab.json')
    print('\n核对完成。结论限于给定明细与受控时序。')

