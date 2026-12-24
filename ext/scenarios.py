"""Twenty scenarios filled in on a form by another person. Times are seconds relative to the key write.
no: (path, os, event, event time, admin login, admin start, admin length, first use of key, trace action, agent method)
event: P power button, G guest agent shutdown, F forced stop, I new instance identifier, S live backup"""
S={
1:('A1','22','P',-60,None,0,0,120,'none',''),
2:('A1','24','F',-45,'key',-75,30,180,'T1',''),
3:('A1','22','G',150,None,0,0,90,'T2',''),
4:('A2','24','P',-35,None,0,0,75,'none',''),
5:('A2','22','F',-120,'pw',-180,60,240,'mtime-install',''),
6:('A2','24','',0,None,0,0,60,'T2',''),
7:('B','22','G',180,'key',-120,260,30,'none','exec'),
8:('B','24','S',-90,'key',-20,150,45,'T2','exec'),
9:('B','22','',0,None,0,0,20,'none','file'),
10:('B','24','P',210,'pw',-45,200,60,'mtime-sshd','file'),
11:('B','22','G',-100,None,0,0,35,'none','sshadd'),
12:('B','24','I',-75,'key',-10,180,50,'T1','sshadd'),
13:('C','22','I',-30,None,0,0,120,'none',''),
14:('C','24','P',-50,None,0,0,300,'none',''),
15:('C','22','I',-240,'key',-15,120,90,'clean','rerun'),
16:('D','22','',0,'pw',-40,180,25,'none',''),
17:('D','24','F',120,'key',-90,210,15,'T2',''),
18:('E','22','G',0,'key',-60,180,None,'none',''),
19:('E','24','I',0,None,0,0,None,'none',''),
20:('X','24','P',-80,'key',-10,150,40,'history','console'),
}
