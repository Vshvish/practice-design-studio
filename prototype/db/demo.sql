INSERT INTO client VALUES (1, 'Учебный заказчик');
INSERT INTO project VALUES
    (1, 1, 'Айдентика кофейни', 'D-001'),
    (2, 1, 'Проект без согласования', 'D-002'),
    (3, 1, 'Проект без спецификации', 'D-003');
INSERT INTO brief VALUES (1, 'Разработать айдентику', 'Посетители кофейни');
INSERT INTO revision VALUES
    (1, 1, 'layouts/d001_v1'), (1, 2, 'layouts/d001_v2'),
    (2, 1, 'layouts/d002_v1'), (3, 1, 'layouts/d003_v1');
INSERT INTO approval VALUES (1, 2, 'approval-D001-v2'), (3, 1, 'approval-D003-v1');
INSERT INTO requirement VALUES
    (1, 'guide', 'pdf'), (1, 'logo', 'svg'), (1, 'preview', 'png'),
    (2, 'logo', 'svg');
INSERT INTO delivery VALUES (1, 1), (1, 2), (1, 3), (2, 1), (3, 1);
INSERT INTO delivery_file VALUES
    (1, 1, 1, 'guide', 'pdf', 1),
    (1, 1, 2, 'guide', 'pdf', 2),
    (1, 1, 3, 'logo', 'png', 1),
    (1, 1, 4, 'draft', 'png', 2),
    (1, 2, 1, 'guide', 'pdf', 2),
    (1, 2, 2, 'logo', 'svg', 2),
    (1, 2, 3, 'preview', 'png', 2),
    (2, 1, 1, 'logo', 'svg', 1);
