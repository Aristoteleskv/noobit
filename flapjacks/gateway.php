<?php
// Local stub: return minimal AMF0 null response so NetConnection.call doesn't hard-fail.
header('Content-Type: application/x-amf');
$data = base64_decode('AAAAAAABAAsvMS9vblJlc3VsdAAALzEAAAAEAQU=');
header('Content-Length: ' . strlen($data));
echo $data;
