<?php

use CodeIgniter\Router\RouteCollection;

/**
 * @var RouteCollection $routes
 */
$routes->get('/', 'Home::index');
$routes->get('/clusters', 'Clusters::index');
$routes->get('/documentation', 'Home::documentation');
$routes->get('/download', 'Home::download');
$routes->get('/explore', 'Home::explore');
$routes->get('/explore/data', 'Home::exploreData');
$routes->get('/explore/export', 'Home::exploreExport');
$routes->post('/blast', 'Blast::index');
$routes->post('/run', 'Project::create');
$routes->get('/export/pymol/([A-Za-z0-9]{6})', 'Export::pymol/$1');
$routes->get('/export/pdb-to-pymol/([A-Za-z0-9]{4})', 'Export::pdb_to_pymol/$1');

$routes->get('/entry/([A-Za-z0-9_-]+)', 'Entry::entry/$1');
$routes->get('/multipro/([A-Za-z0-9_-]+)', 'Entry::multipro/$1');
$routes->post('/probis', 'Search::probis');
$routes->get('/project/([A-Za-z0-9]{6})', 'Search::project/$1');
