# to: where the hand goes. x > 0 is the left of the picture
if WHO == 'chomp':
    do('a', dict(armR=dict(to=(.78, .28, -.3)), armL=dict(**{'from': (-.52, .1, .06)}, to=(-.86, .22, .5), twist=180), morph={('armL', 'grip'): 1.1, ('armR', 'grip'): .6}), [], turn=-.12, look=(-.04, 0, .2), dist=5.9)
    do('b', dict(armR=dict(**{'from': (.52, .1, .06)}, to=(.9, .22, .52), twist=180), armL=dict(**{'from': (-.52, .1, .06)}, to=(-.9, .22, .52), twist=180), morph={'grip': 1.1}), [], turn=.06, look=(-.02, 0, .2), dist=5.9)
if WHO == 'yeti':
    do('a', dict(armR=dict(to=(.36, .72, -.22), twist=-60), armL=dict(**{'from': (-.56, .12, .02)}, to=(-.84, .5, .2), twist=170), morph={'grip': 1}), [(ticket, (-.86, .56, .5), (0, 9, 0))], turn=-.1, look=(-.17, 0, .2), dist=5.9)
    do('b', dict(armR=dict(**{'from': (.56, .12, .05)}, to=(.95, .25, .45), twist=180), armL=dict(**{'from': (-.56, .12, .05)}, to=(-.84, .5, .34), twist=170), morph={('armL', 'grip'): 1}), [(ticket, (-.84, .56, .66), (0, -10, 0))], turn=.04, look=(-.13, 0, .22), dist=6.3)
if WHO == 'goo':
    do('a', dict(armR=dict(to=(.2, .84, -.36), twist=-75), armL=dict(to=(-.46, .8, -.34), twist=75), morph={'grip': .7}), [(stick, (-.14, .98, -.38), (18, 0, 0))], turn=-.12, look=(0, 0, .24), dist=5.9, lid=.62)
    do('b', dict(armR=dict(to=(.2, .84, -.27), twist=-75), armL=dict(to=(-.46, .8, -.21), twist=75), morph={'grip': .7}), [(stick, (-.14, .98, -.27), (18, 12, 0))], turn=.08, look=(0, 0, .24), dist=5.9, lid=1.0)
